from dotenv import load_dotenv
from json import JSONDecodeError, loads
from os import getenv
from regex import escape, search
import requests
from requests_oauthlib import OAuth1
from tqdm import tqdm
from tools.misc import get_database, QueryError
from tools.lintfix_wikis import ignored_pages
import urllib

load_dotenv()
USER_AGENT = loads(getenv("USER-AGENT"))
OAUTH_KEY = loads(getenv("OAUTH"))
_AUTH = OAuth1(OAUTH_KEY[0], OAUTH_KEY[1], OAUTH_KEY[2], OAUTH_KEY[3])
del OAUTH_KEY
db, cursor = get_database()
cursor.execute("SELECT * from incubator_testwikis_to_avoid;")
incubator_testwikis_to_avoid = cursor.fetchall()
db.close()
ignored_pages += [escape(x[0]) for x in incubator_testwikis_to_avoid]
ignored_pages = set(ignored_pages)

# Important note: Local account must exist on the wiki in order to use OAuth and the API.


def get_lint_errors(lint_type: str | bool = None, namespaces: str | bool = None, url: str = "https://en.wikipedia.org", limit: int = 0) -> set:
    S = requests.Session()
    S.auth, S.headers = _AUTH, USER_AGENT
    if type(lint_type) is str:
        lint_type.replace("+", "%7C")
    if type(namespaces) is str:
        lint_type.replace("+", "%7C")
    data = loads(S.get(url+"/w/api.php?action=query&format=json&meta=linterstats&formatversion=2").text)
    total = 0
    for lint_error in lint_type.split("%7C"):
        total += data["query"]["linterstats"]["totals"][lint_error]
    divisor = total / 320  # Purely guessing, I don't know if there's a ratio or some other total I'm missing
    max = int((total // (500+divisor))+2)  # And there's some weird fluctuation that happens sometimes
    if lint_type and not namespaces:
        api_query = f"{url}/w/api.php?action=query&format=json&prop=&list=linterrors&formatversion=2&lntcategories={lint_type}&lntlimit=500"
    elif not lint_type and namespaces:
        api_query = f"{url}/w/api.php?action=query&format=json&prop=&list=linterrors&formatversion=2&lntlimit=500&lntnamespace={namespaces}"
    elif not lint_type and not namespaces:
        api_query = f"{url}/w/api.php?action=query&format=json&prop=&list=linterrors&formatversion=2&lntlimit=500"
    else:
        api_query = f"{url}/w/api.php?action=query&format=json&prop=&list=linterrors&formatversion=2&lntcategories={lint_type}&lntlimit=500&lntnamespace={namespaces}"
    full_list, lint_list = [], set()

    lntfrom = None
    bar = tqdm(desc=url+" Lint errors", total=max*500)
    while True:
        bar.update(500)
        if lntfrom:
            r = S.get(api_query+"&lntfrom={}".format(lntfrom))
        else:
            r = S.get(api_query)
        try:
            decoded = loads(r.text)
        except JSONDecodeError:
            print()
        try:
            full_list = decoded["query"]["linterrors"]
        except Exception as e:
            print(e)
        else:
            for error in full_list:
                try:
                    for page in ignored_pages:
                        if search(page, error["title"]):
                            raise KeyboardInterrupt
                except KeyboardInterrupt:
                    # pass
                    continue
                else:
                    if error["category"] == "obsolete-tag" and error["params"]["name"] != "tt":
                        lint_list.add(error["title"])
                    elif error["category"] != "obsolete-tag":
                        lint_list.add(error["title"])
                    if "name" in error["templateInfo"].keys() and not search(r"^#", error["templateInfo"]["name"]):
                        lint_list.add(error["templateInfo"]["name"])
                """
                for key in count.keys():
                    if search(key, error["title"]):
                        count[key] += 1
                try:
                    params[error["params"]["name"]] += 1
                except KeyError:
                    params[error["params"]["name"]] = 1

            # Mostly for counting
            for key, value in count.items():
                print(key+": "+str(value))

            for param, value in params.items():
                print(param+": "+str(value))
            """
        try:
            decoded["warnings"]
        except KeyError:
            pass
        else:
            raise QueryError(decoded["warnings"]["linterrors"]["warnings"])
        try:
            lntfrom = decoded["continue"]["lntfrom"]
        except KeyError:
            break
        if limit != 0 and len(lint_list) >= limit:
            break
    bar.close()
    del bar
    S.close()
    return lint_list


def get_lint_errors_page(page: str, url: str = "https://en.wikipedia.org"):
    S = requests.Session()
    S.auth, S.headers = _AUTH, USER_AGENT
    i = 0
    while i <= 10:
        r = S.get(f"{url}/w/api.php?action=query&format=json&list=linterrors&formatversion=2&lnttitle={urllib.parse.quote(page)}")
        try:
            loads(r.text)["query"]["linterrors"][0]
        except KeyError:
            i += 1
            continue
        else:
            break
    else:
        return {"query":{"linterrors":[]}}
    return loads(r.text)

