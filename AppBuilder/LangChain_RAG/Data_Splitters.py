import A_doc_loader as docs_loader
from pprint import pprint
from langchain_text_splitters import (
    RecursiveCharacterTextSplitter,
    CharacterTextSplitter,

    )

#Recursive Character Text Splitter
# A. RecursiveCharacter Text splitter
"""
This text splitter is recommended one for generic text. It is parameterized by a list of characters. It tries to split on them in order until chunks are small enough. The default list is ["\n\n", "\n", " ", ""].
This has the effect of trying to keep all paragraphs (and then sentences, and then words) together as long as possible, as those would generically seem to be having strong semantic meaning.
1. How the text would be split by list of characters.
2. How the chunk size is measured by: number of characters.
"""

recursive_splitter = RecursiveCharacterTextSplitter(chunk_size = 500, chunk_overlap = 100)
splitted_docs_pdf = recursive_splitter.split_documents(docs_loader.pdf_documents)
#pprint(splitted_docs_pdf[0])
#pprint(splitted_docs_pdf[1])

print("------------------------")

recursive_splitter2 = RecursiveCharacterTextSplitter(chunk_size = 50, chunk_overlap = 20)
splitted_docs_txt = recursive_splitter2.split_documents(docs_loader.text_documents)

pprint(splitted_docs_pdf[0])
pprint(splitted_docs_pdf[1])

print("------------------------")
#Character Text Splitter
"""
One of the simplest splitter. This splits based on a given character sequence, which defaults `\n\n`. Chunk length is measured by number of characters.
1. How the text is split: by single character separators.
2. How the chunk size is measured: by number of characters.
"""

char_splitter = CharacterTextSplitter(chunk_size = 500, chunk_overlap = 100)
splitted_docs_txt_v2 = char_splitter.split_documents(docs_loader.text_documents)
pprint(splitted_docs_txt_v2[0])
pprint(splitted_docs_txt_v2[1])