# -*- coding: utf-8 -*-
"""
# Copyright (c) 2022 LinkDoc, Inc. All Rights Reserved
# @date    : 2025/09/08
# @author  : guanchangzhan@linkdoc.com
# @brief   : 
"""
import logging
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Union

from kag.common.utils import generate_hash_id
from kag.interface import (
    ReaderABC,
    MappingABC,
    ExtractorABC,
    SplitterABC,
    VectorizerABC,
    PostProcessorABC,
    SinkWriterABC,
    KAGBuilderChain,
    ExternalGraphLoaderABC,
)

logger = logging.getLogger(__name__)

@KAGBuilderChain.register("cdss_disease_v1_builder_chain")
class CdssDiseaseV1BuilderChain(KAGBuilderChain):
    """
    A class representing a default unstructured builder chain, used to build a knowledge graph from unstructured text data such as txt and pdf files.
    It consists of a reader, splitter, extractor, vectorizer, optional post-processor, and writer components.
    """

    def __init__(
        self,
        reader: ReaderABC,
        splitter: SplitterABC = None,
        extractor: Union[ExtractorABC, List[ExtractorABC]] = None,
        vectorizer: VectorizerABC = None,
        writer: SinkWriterABC = None,
        post_processor: PostProcessorABC = None,
    ):
        """
        Initializes the DefaultUnstructuredBuilderChain instance.

        Args:
            reader (ReaderABC): The reader component to be used.
            splitter (SplitterABC): The splitter component to be used.
            extractor (Union[ExtractorABC, List[ExtractorABC]]): The extractor component to be used.
            vectorizer (VectorizerABC): The vectorizer component to be used.
            writer (SinkWriterABC): The writer component to be used.
            post_processor (PostProcessorABC, optional): The post-processor component to be used. Defaults to None.
        """
        self.reader = reader
        self.splitter = splitter
        self.extractor = extractor
        self.vectorizer = vectorizer
        self.post_processor = post_processor
        self.writer = writer

    def build(self, **kwargs):
        pass

    def invoke(self, input_data, max_workers=10, **kwargs):
        """
        Invokes the builder chain to process the input file.

        Args:
            file_path: The path to the input file to be processed.
            max_workers (int, optional): The maximum number of threads to use. Defaults to 10.
            **kwargs: Additional keyword arguments.

        Returns:
            List: The final output from the builder chain.
        """

        def execute_node(node, node_input, **kwargs):
            if not isinstance(node_input, list):
                node_input = [node_input]
            node_output = []
            for item in node_input:
                output = node.invoke(item, **kwargs)
                node_output.extend(output)
            return node_output

        def run_extract(chunk):
            flow_data = [chunk]
            input_key = chunk.hash_key
            for node in [
                self.extractor,
                self.vectorizer,
                self.post_processor,
                self.writer,
            ]:
                if node is None:
                    continue
                flow_data = execute_node(node, flow_data, key=input_key)
            return flow_data

        reader_output = self.reader.invoke(input_data, key=generate_hash_id(input_data))

        if self.splitter:
            splitter_output = []
            for chunk in reader_output:
                splitter_output.extend(self.splitter.invoke(chunk, key=chunk.hash_key))
        else:
            splitter_output = reader_output

        processed_chunk_keys = kwargs.get("processed_chunk_keys", set())
        filtered_chunks = []
        processed = 0
        for chunk in splitter_output:
            if chunk.hash_key not in processed_chunk_keys:
                filtered_chunks.append(chunk)
            else:
                processed += 1
        logger.debug(
            f"Total chunks: {len(splitter_output)}. Checkpointed: {processed}, Pending: {len(filtered_chunks)}."
        )

        result = []
        if max_workers <= 1:
            for chunk in filtered_chunks:
                ret = run_extract(chunk)
                result.extend(ret)
        else:
            with ThreadPoolExecutor(max_workers) as executor:
                futures = [executor.submit(run_extract, chunk) for chunk in filtered_chunks]

                from tqdm import tqdm

                for inner_future in tqdm(
                        as_completed(futures),
                        total=len(futures),
                        desc="KAG Extraction From Chunk",
                        position=1,
                        leave=False,
                ):
                    ret = inner_future.result()
                    result.extend(ret)
        return result
