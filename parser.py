from bs4 import BeautifulSoup

def extract_data(html):

    soup = BeautifulSoup(html, "lxml")

    paragraphs = soup.find_all("p")

    data = []

    for p in paragraphs:

        text = p.get_text(strip=True)

        if text:
            data.append({
                "Paragraph": text
            })

    return data