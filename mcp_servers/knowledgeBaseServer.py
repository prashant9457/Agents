from datetime import datetime
from fastmcp import FastMCP
from knowledgeBase.rag import search_documents
import logging

logger = logging.getLogger(__name__)

mcp = FastMCP("Knowledge Base Server") #server name 

@mcp.tool()  #this method returns a decorator its still a func
def search_knowledge_base(query):
    """Searches the knowledge base for relevant documents based on the query and returns the top results."""
    result = search_documents(query, top_k=3)
    logger.info(f"    ⤷ knowledgeBase Search {query}")
    for r in result:
        logger.info(f"    ⤷ {r['score']:.2f} : {r['source'][:100]}...")

    blocks = []

    for r in result:
        sourcefile = r['source']
        chunk_text = r['text']
        header = f"[{sourcefile}]"
        block = f"{header}\n{chunk_text}"
        blocks.append(block)
              
    return "\n\n".join(blocks)


mcp.run() #show_banner=True