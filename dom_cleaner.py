from bs4 import BeautifulSoup

def clean_dom(html_content: str) -> str:
    """
    Strips out noisy elements from the HTML before passing to the LLM.
    Removes headers, footers, ads, script, style, and navigation tags.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    
    # Define noisy tags that don't add semantic value to the web content
    noisy_elements = [
        'script', 'style', 'noscript', 'meta', 'link', 'header', 'footer', 
        'nav', 'aside', 'svg', 'canvas', 'iframe', 'form', 'button'
    ]
    
    # Remove all globally noisy tags
    for tag in soup(noisy_elements):
        tag.decompose()
        
    # Remove elements by class names or ids typically used for ads or popups
    noisy_fragments = soup.find_all(lambda tag: tag.has_attr('class') and any(
        c.lower() in ['ad', 'ads', 'advertisement', 'popup', 'modal', 'cookie', 'banner', 'consent']
        for c in tag['class']
    ))
    for fragment in noisy_fragments:
        fragment.decompose()

    # Get body text or just string representation
    # This greatly reduces context tokens instead of raw HTML
    cleaned_html = soup.body.decode_contents() if soup.body else soup.decode_contents()
    
    # Remove extensive whitespace
    lines = (line.strip() for line in cleaned_html.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text_content = '\n'.join(chunk for chunk in chunks if chunk)
    
    return text_content
