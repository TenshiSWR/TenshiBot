from multiprocessing import freeze_support, Process
from tasks.lintfix import lintfix
from time import sleep
from tools.lintfix_wikis import wikis_config
from tools.misc import load_task

processes = []
process_limit = 2
process_wait_time = 60


def global_lintfix():
    #freeze_support()
    for wiki, data in wikis_config.items():
        #print("Global lintfix: {}".format(wiki))
        if not data[3] or data[1]:
            #print("Skipped {} because of bad config".format(wiki))
            continue
        while True:
            if len(processes) < process_limit:
                processes.append(Process(target=load_task, args=("tasks.lintfix", data[4], wiki, ), daemon=True))
                processes[-1].start()
                break
            else:
                #print("Global lintfix: Sleeping")
                sleep(process_wait_time)
            x = 0
            while x < len(processes):
                if processes[x].is_alive():
                    x += 1
                else:
                    #print("Global lintfix: Freed up a process slot")
                    del processes[x]
                    x = 0
        if wiki == [_ for _ in wikis_config.keys()][-1]:
            processes[-1].join()

    while len(processes):
        x = 0
        while x < len(processes):
            if processes[x].is_alive():
                x += 1
            else:
                del processes[x]
                x = 0
        sleep(process_wait_time)

