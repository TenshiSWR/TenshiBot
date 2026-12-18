from datetime import datetime
import pywikibot
import regex
from tools.summaries import TASK8_CREATE_SUMMARY

site = pywikibot.Site()

usernames = regex.findall(r"\# ?\{.*User: *(?! *Your username)([^|]*)(?:\||]])", pywikibot.Page(site, "Wikipedia:WikiCup/{} signups".format(datetime.utcnow().year)).text)
usernames = [username[0].upper()+username[1:] for username in usernames if pywikibot.User(site, username).isRegistered()]
pages = ["Wikipedia:WikiCup/History/{}/Submissions/".format(datetime.utcnow().year)+username for username in usernames]

for page in pages:
    page = pywikibot.Page(site, page)
    summary = TASK8_CREATE_SUMMARY
    if page.exists():
        continue
    page.text = "{{subst:User:TenshiBot/WikiCup setup template}}"
    page.save(summary=TASK8_CREATE_SUMMARY, minor=False)

