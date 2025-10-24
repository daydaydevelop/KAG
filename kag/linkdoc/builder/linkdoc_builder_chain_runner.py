# -*- coding: utf-8 -*-
"""
# Copyright (c) 2022 LinkDoc, Inc. All Rights Reserved
# @date    : 2025/09/10
# @author  : guanchangzhan@linkdoc.com
# @brief   : 
"""
import os
import traceback
import logging
import asyncio
import threading
from typing import Dict
from tqdm.asyncio import tqdm
from kag.common.conf import KAGConstants, KAGConfigAccessor
from kag.common.registry import Registrable
from kag.common.utils import reset, bold, red, generate_hash_id
from kag.common.checkpointer import CheckpointerManager
from kag.interface import KAGBuilderChain, ScannerABC
from kag.interface.builder.base import BuilderComponentData
from kag.builder.model.sub_graph import SubGraph
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor, as_completed
from kag.common.registry import import_modules_from_path
from kag.builder.runner import generate_hash_id_and_abstract, BuilderChainRunner


logger = logging.getLogger()


@BuilderChainRunner.register("linkdoc_builder_chain_runner")
class LinkdocBuilderChainRunner(Registrable):
    """
    A class that manages the execution of a KAGBuilderChain with parallel processing and checkpointing.

    This class provides methods to initialize the runner, process input data, and manage checkpoints for tracking processed data.
    """

    def __init__(
        self,
        scanner: ScannerABC,
        chain: KAGBuilderChain,
        num_chains: int = 2,
        num_threads_per_chain: int = 8,
        max_concurrency: int = 100,
        **kwargs,
    ):
        """
        Initializes the BuilderChainRunner instance.

        Args:
            scanner (ScannerABC): The source scanner to generate input data.
            chain (KAGBuilderChain): The builder chain to process the input data.
            num_chains (int, optional): The number of parallel threads to use, with each thread launching a builder chain instance. Defaults to 2.
            num_threads_per_chain (int, optional): The number of parallel workers within a builder chain. Defaults to 8.
            ckpt_dir (str, optional): The directory to store checkpoint files. Defaults to "./ckpt".
        """
        self.scanner = scanner
        self.chain = chain
        self.num_chains = num_chains
        self.num_threads_per_chain = num_threads_per_chain
        self.max_concurrency = max_concurrency
        task_id = kwargs.get(KAGConstants.KAG_QA_TASK_CONFIG_KEY, None)
        kag_config = KAGConfigAccessor.get_config(task_id)
        kag_project_config = kag_config.global_config
        self.ckpt_dir = kag_project_config.ckpt_dir

        self.checkpointer = CheckpointerManager.get_checkpointer(
            {
                "type": "txt",
                "ckpt_dir": self.ckpt_dir,
                "rank": self.scanner.sharding_info.get_rank(),
                "world_size": self.scanner.sharding_info.get_world_size(),
            }
        )

    def invoke(self, input):
        """
        Processes the input data using the builder chain in parallel and manages checkpoints.

        Args:
            input: The input data to be processed.
        """

        def process(data, data_id, data_abstract):
            try:
                result = self.chain.invoke(
                    data,
                    max_workers=self.num_threads_per_chain,
                )
                return data, data_id, data_abstract, result
            except Exception:
                traceback.print_exc()
                return None

        def write_to_ckpt(result):
            item, item_id, item_abstract, chain_output = result
            info = {}
            num_nodes = 0
            num_edges = 0
            num_subgraphs = 0

            for item in chain_output:
                if isinstance(item, BuilderComponentData):
                    item = item.data
                if isinstance(item, SubGraph):
                    num_nodes += len(item.nodes)
                    num_edges += len(item.edges)
                    num_subgraphs += 1
            info = {
                "num_nodes": num_nodes,
                "num_edges": num_edges,
                "num_subgraphs": num_subgraphs,
            }
            self.checkpointer.write_to_ckpt(
                item_id, {"abstract": item_abstract, "graph_stat": info}
            )

        success = 0
        total = 0
        try:
            if self.num_chains <= 1:
                for item in self.scanner.generate(input):
                    item_id, item_abstract = generate_hash_id_and_abstract(item)
                    result = process(item, item_id, item_abstract)
                    total += 1
                    if result is not None:
                        write_to_ckpt(result)
                        success += 1
            else:
                with ThreadPoolExecutor(self.num_chains) as executor:
                    for item in self.scanner.generate(input):
                        item_id, item_abstract = generate_hash_id_and_abstract(item)
                        # if self.checkpointer.exists(item_id):
                        #     continue
                        fut = executor.submit(
                            process,
                            item,
                            item_id,
                            item_abstract,
                        )
                        futures.append(fut)
                        total += 1

                    success = 0
                    from tqdm import tqdm

                    for future in tqdm(
                        as_completed(futures),
                        total=len(futures),
                        desc="Progress",
                        position=0,
                    ):
                        result = future.result()
                        if result is not None:
                            write_to_ckpt(result)
                            success += 1
        except SystemExit:
            raise
        except:
            traceback.print_exc()
        CheckpointerManager.close()
        msg = (
            f"{bold}{red}Done process {total} records, with {success} successfully processed and {total-success} failures encountered.\n"
            f"Please access this file to obtain detailed task statistics.{reset}"
        )
        print(msg)
