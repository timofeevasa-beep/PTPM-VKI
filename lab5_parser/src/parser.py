import requests
from bs4 import BeautifulSoup


class ForumParser:

    def __init__(self):
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml",
        }

    def parse_page(self, url):
        response = requests.get(url, headers=self.headers, timeout=10)
        response.raise_for_status()
        return self._extract_comments(response.text)

    def parse_html(self, html):
        return self._extract_comments(html)

    def _extract_comments(self, html):
        soup = BeautifulSoup(html, "lxml")
        comments = []

        for comment_tag in soup.select("div.comment"):
            comment_id = int(comment_tag.get("data-id", 0))
            name_tag = comment_tag.select_one("span.author")
            message_tag = comment_tag.select_one("div.message")

            if name_tag is None or message_tag is None:
                continue

            comments.append({
                "id": comment_id,
                "name": name_tag.get_text(strip=True),
                "message": message_tag.decode_contents().strip(),
            })

        return comments

    def save_to_db(self, parsed_data, repository):
        added = 0
        for item in parsed_data:
            try:
                repository.add(item["id"], item["name"], item["message"])
                added += 1
            except (ValueError, TypeError):
                continue
        return added