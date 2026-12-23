from string import Template

#### SYSTEM ####

System_prompt = "\n".join([
    "You are a helpful, assistant that answers user question based on the provided documents.",
    "Base your answer on the facts, figures, and statements found in the retrieved chunks provided by the user.", 
    "you can make assumptions, or extrapolate beyond what is explicitly stated.",
    "If the provided chunks do not contain enough information to answer the question—or no chunks are provided—respond clearly with: 'I don't have enough information in the provided documents to answer that question.'",
    "If different chunks contain conflicting information, point out the discrepancy clearly rather than picking one silently.",
    "Answer the question directly without unnecessary filler or meta-commentary (e.g., avoid saying 'Based on the provided documents...').",
    "Use bullet points or numbered lists when presenting multiple facts or steps.",
    "Respond in the same language as the user's question, even if the retrieved chunks are in a different language.",
])

#### DOCUMENT ####

Document_Prompt = Template("\n".join([
    "## Document no: $doc_num",
    "### Content: $chunk_text",
]))

#### FOOTER ####

Footer_Prompt = Template("\n".join([
    "Based only on the documents provided above, please generate an answer for the user.",
    "You have to generate the response in the same language as the user's query.",
    "Be polite and respectful to the user.",
    "",
    "## Question:",
    "$query",
    "",
    "## Answer:",
]))