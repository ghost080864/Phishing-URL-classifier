"""
Create a SYNTHETIC labelled URL dataset (data/urls.csv): 1 = phishing, 0 = legitimate.

The URLs are generated from patterns, not collected from the internet, so this
is for learning and demos. For real results, train on a public dataset
(for example from PhishTank or Kaggle) using:  python train.py --data your.csv
"""
import csv
import random

random.seed(42)

LEGIT_DOMAINS = [
    "google.com", "wikipedia.org", "github.com", "stackoverflow.com", "amazon.in", "flipkart.com",
    "youtube.com", "linkedin.com", "microsoft.com", "apple.com", "nytimes.com", "bbc.co.uk",
    "python.org", "mozilla.org", "cloudflare.com", "medium.com", "coursera.org", "nptel.ac.in",
    "irctc.co.in", "sbi.co.in", "hdfcbank.com", "icicibank.com", "paytm.com", "swiggy.com",
    "zomato.com", "netflix.com", "spotify.com", "reddit.com", "twitter.com", "instagram.com",
]
LEGIT_PATHS = ["/user123", "/ghost080864", "/dp/B07XJ8C8F5", "/watch?v=dQw4w9WgXcQ", "/2026/11/29/story-1234", "/orders/4821937",
               "/in/rahul-sharma-9a8b7c", "/r/learnpython/comments/1abc2de", "/product/8871/phone-case", "/issues/42","", "/", "/about", "/products", "/help/contact", "/news/2026/10/article-title", "/docs/getting-started",
               "/search", "/careers", "/login", "/account/settings", "/blog/how-to-learn-python", "/en/pricing"]
LEGIT_SUBS = ["www", "www", "www", "docs", "mail", "support", "blog", "accounts", "m", ""]

BRANDS = ["paypal", "google", "amazon", "apple", "microsoft", "netflix", "paytm", "sbi", "hdfc", "flipkart", "instagram", "irctc"]
RISKY_TLDS = ["top", "xyz", "tk", "ml", "ga", "click", "work", "icu", "buzz", "cam"]
NORMAL_TLDS = ["com", "net", "org", "in", "info"]
WORDS = ["login", "verify", "secure", "update", "account", "confirm", "signin", "wallet", "kyc", "refund", "reward", "support"]
SHORT = ["bit.ly", "tinyurl.com", "cutt.ly", "rb.gy", "is.gd"]


def rnd_token(n=6):
    return "".join(random.choice("abcdefghijklmnopqrstuvwxyz0123456789") for _ in range(n))


def make_legit():
    d = random.choice(LEGIT_DOMAINS)
    sub = random.choice(LEGIT_SUBS)
    host = f"{sub}.{d}" if sub else d
    path = random.choice(LEGIT_PATHS)
    q = ""
    if random.random() < 0.25:
        q = "?" + random.choice(["id", "q", "ref", "page"]) + "=" + rnd_token(random.randint(2, 8))
    scheme = "https" if random.random() < 0.93 else "http"
    return f"{scheme}://{host}{path}{q}"


def make_phish():
    kind = random.random()
    brand = random.choice(BRANDS)
    word = random.choice(WORDS)
    if kind < 0.22:      # brand + words on a risky or odd domain
        host = f"{brand}-{word}-{rnd_token(4)}.{random.choice(RISKY_TLDS)}"
    elif kind < 0.40:    # brand hidden in a subdomain
        host = f"{brand}.com.{word}-{rnd_token(5)}.{random.choice(RISKY_TLDS + NORMAL_TLDS)}"
    elif kind < 0.52:    # raw IP address
        host = ".".join(str(random.randint(1, 254)) for _ in range(4))
    elif kind < 0.62:    # misspelling
        host = brand.replace("a", "4", 1).replace("o", "0", 1) + f"-{word}.{random.choice(NORMAL_TLDS + RISKY_TLDS)}"
    elif kind < 0.70:    # shortener
        return f"https://{random.choice(SHORT)}/{rnd_token(7)}"
    elif kind < 0.78:    # '@' trick
        host = f"{brand}.com@{rnd_token(8)}.{random.choice(RISKY_TLDS)}"
    elif kind < 0.86:    # lots of subdomains
        host = ".".join([word, brand, "account", rnd_token(4)]) + f".{random.choice(NORMAL_TLDS + RISKY_TLDS)}"
    else:                # looks fairly clean (hard cases)
        host = f"{rnd_token(random.randint(6, 10))}.{random.choice(NORMAL_TLDS)}"
    path = random.choice(["/login", "/verify/account", "/secure/update.php", "/confirm?id=" + rnd_token(10), f"/{word}/{brand}", "", "/index.html", "/" + rnd_token(8), "/user" + str(random.randint(10, 99999))])
    port = ":8080" if random.random() < 0.08 else ""
    scheme = "https" if random.random() < 0.45 else "http"   # phishing sites also use HTTPS
    return f"{scheme}://{host}{port}{path}"


def main(n_each=3000, noise=0.02):
    rows = [(make_legit(), 0) for _ in range(n_each)] + [(make_phish(), 1) for _ in range(n_each)]
    rows = [(u, (1 - y) if random.random() < noise else y) for u, y in rows]   # a little label noise
    random.shuffle(rows)
    with open("data/urls.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["url", "label"])
        w.writerows(rows)
    print(f"Wrote data/urls.csv with {len(rows)} URLs ({n_each} per class, {int(noise * 100)}% label noise)")


if __name__ == "__main__":
    main()
