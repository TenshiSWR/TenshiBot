import pywikibot
import regex
from tools.misc import log_file, NoChange
site = pywikibot.Site()


def fix_multiline_misnests(page: str, text: str) -> str:
    tags = ["abbr", "b", "bdi", "bdo", "big", "cite", "code", "data", "dfn", "em", "font", "i", "kbd", "mark", "q", "rb", "rp", "rt", "rtc", "ruby", "s", "samp", "small", "span", "strong", "sub", "sup", "time", "tt", "u", "var"]
    misnests = {}
    if regex.search(r"<\/?blockquote>", text, flags=regex.I):  # Tags that change line rendering.
        return text  # In future these should be checked for whether they impact anything relevant or not rather than blanket exclusions
    x = 0
    while x < len(tags):
        if not regex.search(r"<{}(?: [^>]*?)?>".format(tags[x]), text, flags=regex.I):
            tags.pop(x)
        else:
            x += 1
    for tag in tags:
        lines = text.split("\n")
        stop = False
        misnests["<{}>".format(tag)], misnests["</{}>".format(tag)] = [], []
        cot, cct = "<{}>".format(tag), "</{}>".format(tag)  # Current opening/closing tag
        for i, line in enumerate(lines):
            opening_tag = len(regex.findall("<{}(?: [^>]*?)?>".format(tag), line, flags=regex.I))-len(regex.findall(r"<nowiki>.*<{}(?: [^>]*?)?>.*<\/nowiki>".format(tag), line, flags=regex.I))
            closing_tag = len(regex.findall(regex.escape(cct), line, flags=regex.I))-len(regex.findall(r"<nowiki>.*{}.*<\/nowiki>".format(regex.escape(cct)), line, flags=regex.I))
            if opening_tag > closing_tag:
                misnests[cot].append((len(regex.findall(r"[\*#:;]*", line, flags=regex.I)[0]), i))
            if opening_tag < closing_tag:
                misnests[cct].append((len(regex.findall(r"[\*#:;]*", line, flags=regex.I)[0]), i))
        # This whole segment is a big sprawling mess and needs to be cut down and simplified.
        #print("Misnests: "+str(misnests))
        if len(misnests[cot]) < 1 or len(misnests[cct]) < 1:
            #print("Skipping {}, something is wrong with the amount of {} tags".format(page, cot))
            #print("{}: {}, {}: {}".format(cot, misnests[cot], cct, misnests[cct]))
            #log_file("Skipped [[{}]], something is wrong with the amount of {} tags".format(page, cot), "skips.txt")
            continue
        i = 0
        while i < len(misnests[cct]):
            if misnests[cct][i][1] < misnests[cot][0][1]:
                #print("(Filtering 1) Removed {}".format(misnests[cct][0]))
                misnests[cct].pop(i)
                i = 0
            else:
                i += 1
        if len(misnests[cot]) == len(misnests[cct]):
            i = 0
            while i < len(misnests[cct]):
                if misnests[cct][i][1] < misnests[cot][i][1]:
                    #print("(Filtering 2) Removed {}".format(misnests[cct][0]))
                    misnests[cct].pop(i)
                    i = 0
                else:
                    i += 1
        i = 0
        while i < len(misnests[cot]):
            no_more = False
            for x in range(len(misnests[cct])):
                try:
                    if misnests[cot][i+1][1] < misnests[cct][x][1]:
                        #print("(Filtering 3) Removed {}".format(misnests[cot][x]))
                        misnests[cot].pop(i)
                    else:
                        i += 1
                except IndexError:
                    no_more = True
                    break
            if no_more or not misnests[cct]:
                break
        if not len(misnests[cot]) or not len(misnests[cct]) or len(misnests[cot]) != len(misnests[cct]):
            continue
        # To look for anything that renders an entirely new line
        x = 0
        while x < len(misnests[cot]):
            #print("x: {}".format(x))
            #print("{}: {} {}: {}".format(cot, misnests[cot], cct, misnests[cct]))
            for y in lines[misnests[cot][x][1]:misnests[cct][x][1]]:
                if regex.search(r"^$", y, flags=regex.M):
                    #print("(Filtering 4) Empty line {}-{}".format(misnests[cot][x][1], misnests[cct][x][1]))
                    break
                elif regex.search(r"^ *[\*#:;]", y, flags=regex.M):
                    #print("(Filtering 4) List", lines.index(y))
                    break
                elif regex.search(r"^----$", y, flags=regex.M):
                    #print("(Filtering 4) Horizontal rule")
                    break
            else:
                del misnests[cot][x], misnests[cct][x]
                x = 0
                continue
            x += 1
        if len(misnests[cot]) != len(misnests[cct]):
            print("Skipping {}, something is wrong with the amount of {} tags (post filtering)".format(page, cot))
            log_file("Skipped [[{}]], something is wrong with the amount of {} tags (post filtering)".format(page, cot), "skips.txt")
            stop = True
        print("(Post filtering) {}: {}, {}: {}".format(cot, misnests[cot], cct, misnests[cct]))
        #for misnest in misnests[cot]:
        #    print("<s> ({})".format(misnest[1])+str(lines[misnest[1]]))
        #for misnest in misnests[cct]:
        #    print("</s> ({})".format(misnest[1])+str(lines[misnest[1]]))
        if stop:
            continue
        # Each and every bug with this script makes me want to not touch this even more
        # 1. Apply a closing tag to the end of the first line the misnest is on (unless it's a heading then do something else)
        # 2. Apply an opening tag to the start of the last line after any markup or whitespace (unless it's a heading then do something else)
        # 3. Go through the rest of the lines up until the last one and do something (unless it's a heading then do something else)
        fixes = []
        for i in range(len(misnests[cot])):
            try:
                _ = regex.search(r"<{}( [^>]*?)?>".format(tag), lines[misnests[cot][i][1]]).group(1)
            except AttributeError:
                _ = ""
            if _ is None:
                _ = ""
            if regex.search(r"^==+.*=*", lines[misnests[cot][i][1]]):  # 1.
                fixes.append((misnests[cot][i][1], regex.sub(r"^( *==+ *)(?:<{}{}>)?([^<]+)(?:{})?( *==+ *)$".format(tag, _, regex.escape(cct)), r"\1<{}{}>\2{}\3".format(tag, _, cct), lines[misnests[cot][i][1]], flags=regex.I)))
            elif regex.search(r"^\|? *<[^\/][^<>]*?> *$", lines[misnests[cot][i][1]], flags=regex.M):
                fixes.append((misnests[cot][i][1], lines[misnests[cot][i][1]]+cct))
            if regex.search(r"^==+.*=*", lines[misnests[cct][i][1]]):  # 2.
                fixes.append((misnests[cct][i][1], regex.sub(r"^(==+ *)(?:<{}{}>)?([^<]+)(?:{})?( *==+ *)$".format(tag, _, regex.escape(cct)), r"\1<{}{}>\2{}\3".format(tag, _, cct), lines[misnests[cct][i][1]], flags=regex.I)))
            elif regex.search(r"^ *<\/[^<>]*?>", lines[misnests[cct][i][1]], flags=regex.M):
                fixes.append((misnests[cct][i][1], regex.sub(r"^([\*#:; ]*)(.*)$", r"\1<{}{}>\2".format(tag, _), lines[misnests[cct][i][1]], flags=regex.I)))
            last_line_index = len(lines)-1
            for y in range(misnests[cot][i][1], misnests[cct][i][1]+1):  # 3.
                #print(y, last_line_index)
                is_not_last_line = y < last_line_index
                is_heading_f = lambda x: regex.search(r"^==+.*=*", x, flags=regex.M)
                is_heading, is_past_heading = is_heading_f(lines[y]), is_heading_f(lines[y-1])
                prior_line_ignore_check = (lines[y-1] == "" or any([True for x in fixes if x[0] == y-1 and regex.search(r"<((?<!\/)\w+)(?: [^>]*)?> *<\/\1>", x[1])]) or is_past_heading or lines[y-1] == "----")
                is_list = regex.search(r"^ *[\*#:;]", lines[y], flags=regex.M)
                is_past_list = regex.search(r"^ *[\*#:;]", lines[y-1], flags=regex.M)
                if is_not_last_line:
                    is_future_heading = is_heading_f(lines[y+1])
                    is_future_list = regex.search(r"^ *[\*#:;]", lines[y+1], flags=regex.M)
                    future_line_ignore_check = (lines[y+1] == "" or any([True for x in fixes if x[0] == y+1 and regex.search(r"<((?<!\/)\w+)(?: [^>]*)?> *<\/\1>", x[1])]) or is_future_heading or lines[y+1] == "----")
                    lone_future_closing_tag = is_not_last_line and regex.search(r"^ *<\/{}> *$".format(tag), lines[y+1], flags=regex.I|regex.M)
                else:
                    is_future_heading = is_future_list = future_line_ignore_check = lone_future_closing_tag = False
                if is_heading and not regex.search(r"<nowiki>.*==+.*=*.*<\/nowiki>", lines[y]):
                    fixes.append((y, regex.sub(r"^(==+)(?:<{}{}>)?([^<]+)(?:{})?((?<!=)==+ *)$".format(tag, _, regex.escape(cct)), r"\1<{}{}>\2{}\3".format(tag, _, cct), lines[y], flags=regex.I|regex.M)))
                elif lines[y] == "----" or lines[y] == "":
                    pass
                elif is_not_last_line and prior_line_ignore_check and (lines[y+1] == "" or any([True for x in fixes if x[0] == y+1 and regex.search(r"<((?<!\/)\w+)(?: [^>]*)?> *<\/\1>", x[1])]) or is_future_heading or lines[y+1] == "----"):
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2{}".format(tag, _, cct), lines[y], flags=regex.I|regex.M)))
                elif prior_line_ignore_check and (not is_not_last_line and lone_future_closing_tag):
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2{}".format(tag, _, cct), lines[y], flags=regex.I|regex.M)))
                elif prior_line_ignore_check and not is_list and (y == last_line_index or (not is_future_list and not lone_future_closing_tag and not is_future_heading) or lines[y+1] == "----"):
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2".format(tag, _), lines[y], flags=regex.I|regex.M)))
                elif is_not_last_line and future_line_ignore_check and not is_list:
                    fixes.append((y, lines[y]+cct))
                elif is_list:
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2{}".format(tag, _, cct), lines[y], flags=regex.I|regex.M)))
                elif is_not_last_line and prior_line_ignore_check and is_future_list:
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2{}".format(tag, _, cct), lines[y], flags=regex.I|regex.M)))
                elif is_not_last_line and is_future_list:
                    fixes.append((y, lines[y]+cct))
                elif is_not_last_line and is_past_list and not lone_future_closing_tag:
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2".format(tag, _), lines[y], flags=regex.I|regex.M)))
                elif is_not_last_line and is_past_list and lone_future_closing_tag:
                    fixes.append((y, regex.sub(r"^([\*#:; ]*)(.+)$", r"\1<{}{}>\2{}".format(tag, _, cct), lines[y], flags=regex.I|regex.M)))
                elif is_not_last_line and lone_future_closing_tag:
                    fixes.append((y, lines[y]+cct))
        # Post-post filtering & cleanup
        # Mainly for the issues in post which can't be filtered till after
        i, z = 0, 0
        while i < len(fixes):
            # 1. Get a list of the tags
            # 2. Get a closing tag
            # 3. Compare it to all opening tags, remove the opening tag and closing tag in the list if they match and go back to step 2 starting over, else go back to step 2 for a new closing tag
            opening_tag, closing_tag = regex.findall(r"<(?:(?!(?:br *>|\!--|-{1,2}|"+tag+r"))[^\/<>])+>", fixes[i][1], flags=regex.I), regex.findall(r"</(?:(?!(?:{}))[^<>])+>".format(tag), fixes[i][1], flags=regex.I)
            while z < len(closing_tag):
                _ = regex.sub(r"<\/(.*)>", r"\1", closing_tag[z].lower(), flags=regex.I).strip()
                x = 0
                while x < len(opening_tag):
                    if regex.search(r"<{}(?: [^>]*)?>".format(_), opening_tag[x].lower(), flags=regex.I):  # The parser doesn't really care about case, but regex does.
                        break
                    else:
                        x += 1
                        continue
                else:
                    z += 1
                    continue
                opening_tag.pop(x), closing_tag.pop(z)
            z = 0
            if len(opening_tag) or len(closing_tag):
                print("(Post-post filtering) Unclosed html tag ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif regex.search(r"<{}(?: [^>]*?)?>(?:(?!{}).)*?<{}(?: [^>]*?)?>".format(tag, regex.escape(cct), tag), fixes[i][1], flags=regex.I) or regex.search(r"{}(?:(?!<{}(?: [^>]*?)?>).)*?{}".format(regex.escape(cct), tag, regex.escape(cct)), fixes[i][1], flags=regex.I):
                print("(Post-post filtering) Double markup ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif (len(regex.findall(r"\[\[", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\[\[.*<\/nowiki>", fixes[i][1], flags=regex.I))) > (len(regex.findall(r"\]\]", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\]\].*<\/nowiki>", fixes[i][1], flags=regex.I))):
                print("(Post-post filtering) Unclosed wikilink ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif (len(regex.findall(r"\{\{", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\{\{.*<\/nowiki>", fixes[i][1], flags=regex.I))) > (len(regex.findall(r"\}\}", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\}\}.*<\/nowiki>", fixes[i][1], flags=regex.I))):
                print("(Post-post filtering) Unclosed template ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif (len(regex.findall(r"\{\{", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\{\{.*<\/nowiki>", fixes[i][1], flags=regex.I))) < (len(regex.findall(r"\}\}", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\}\}.*<\/nowiki>", fixes[i][1], flags=regex.I))):
                print("(Post-post filtering) Unclosed template ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif (len(regex.findall(r"\{\|", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\{\|.*<\/nowiki>", fixes[i][1], flags=regex.I))) > (len(regex.findall(r"\|\}", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\|\}.*<\/nowiki>", fixes[i][1], flags=regex.I))):
                print("(Post-post filtering) Unclosed table tag ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif (len(regex.findall(r"\{\|", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\{\|.*<\/nowiki>", fixes[i][1], flags=regex.I))) < (len(regex.findall(r"\|\}", fixes[i][1], flags=regex.I))-len(regex.findall(r"<nowiki>.*\|\}.*<\/nowiki>", fixes[i][1], flags=regex.I))):
                print("(Post-post filtering) Unclosed table tag ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif regex.search(r"\{\{(?:(?:block|poem) ?(?:indent|quote)|(?:indent 5|in5))\}\}", fixes[i][1], regex.IGNORECASE):
                print("(Post-post filtering) Block content template or similar ({}): {}".format(fixes[i][0], fixes[i][1]))
            elif regex.search(r"<br *\/?>", fixes[i][1], flags=regex.I):
                print("(Post-post filtering) Lone br tag")
            elif regex.search(r"(?<!.*''.*)''(?:(?:(?!(?:'')).)*)$", fixes[i][1], flags=regex.I):
                print("(Post-post filtering) Unclosed italic tag")
            elif regex.search(r"^ *<[^<>]+>\| *[^{}<>=]+=", fixes[i][1], flags=regex.I|regex.M):
                print("(Post-post filtering) Malformed template parameter")
            elif regex.search(r"^ *<[^<>]+>-{4}<\/[^<>]+>", fixes[i][1], flags=regex.I|regex.M):
                print("(Post-post filtering) Malformed horizontal rule")
            else:
                i += 1
                continue
            for x in range(len(misnests[cot])):
                if misnests[cot][x][1] <= fixes[i][0] <= misnests[cct][x][1]:
                    y = 0
                    while y < len(fixes):
                        if misnests[cot][x][1] <= fixes[y][0] <= misnests[cct][x][1]:
                            fixes.pop(y)
                            y = 0
                        else:
                            y += 1
                    break
            i = 0
        for fix in fixes:
            lines[fix[0]] = fix[1]
        text = "\n".join(lines)
        # Final sanity check because it cannot remove on its own a single </s>
        text = regex.sub(r"^ *(?<!<nowiki>.*?)<{}[^<>]*> *{}(?!<\/nowiki>) *$[\n\r]".format(tag, regex.escape(cct)), "", text, flags=regex.I|regex.M)
        if fixes:
            text = regex.sub(r"(?<!<nowiki>.*?)<{}[^<>]*> *{}(?!<\/nowiki>)".format(tag, regex.escape(cct)), "", text, flags=regex.I)
    #pywikibot.showDiff(pywikibot.Page(site, page).text, text)
    return text
