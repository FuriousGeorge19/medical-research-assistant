#!/usr/bin/env python
"""
Mapper reads in text documents and emits word counts by class.
INPUT:                                                    
    DocID \t true_class \t subject \t body                
OUTPUT:                                                   
    partitionKey \t word \t class0_partialCount,class1_partialCount       

NOTE THE COMMA RATHER THAN THE A \t BETWEEN THE 2 COUNTS    

Instructions:
    You know what this script should do, go for it!
    (As a favor to the graders, please comment your code clearly!)
    
    A few reminders:
    1) To make sure your results match ours please be sure
       to use the same tokenizing that we have provided in
       all the other jobs:
         words = re.findall(r'[a-z]+', text-to-tokenize.lower())
         
    2) Don't forget to handle the various "totals" that you need
       for your conditional probabilities and class priors.
       
Partitioning:
    In order to send the totals to each reducer, we need to implement
    a custom partitioning strategy.
    
    We will generate a list of keys based on the number of reduce tasks 
    that we read in from the environment configuration of our job.
    
    We'll prepend the partition key by hashing the word and selecting the
    appropriate key from our list. This will end up partitioning our data
    as if we'd used the word as the partition key - that's how it worked
    for the single reducer implementation. This is not necessarily "good",
    as our data could be very skewed. However, in practice, for this
    exercise it works well. The next step would be to generate a file of
    partition split points based on the distribution as we've seen in 
    previous exercises.
    
    Now that we have a list of partition keys, we can send the totals to 
    each reducer by prepending each of the keys to each total.
       
"""

import re                                                   
import sys                                                  
import numpy as np      

from operator import itemgetter
import os

#################### YOUR CODE HERE ###################


if os.getenv('mapreduce_job_reduces') == None:
    N = 1  #CHANGE BACK TO 1!
else:
    N = int(os.getenv('mapreduce_job_reduces'))
    

# helper functions
def makeIndex(key, num_reducers = N):
    """
    Mimic the Hadoop string-hash function.
    
    key             the key that will be used for partitioning
    num_reducers    the number of reducers that will be configured
    """
    byteof = lambda char: int(format(ord(char), 'b'), 2)
    current_hash = 0
    for c in key:
        current_hash = (current_hash * 31 + byteof(c))
    return current_hash % num_reducers

# helper function
def makeKeyFile(num_reducers = N):
    KEYS = ["P" + str(x) for  x in range(0, num_reducers)]
    partition_keys = sorted(KEYS, key=lambda k: makeIndex(k,num_reducers))

    return partition_keys


# call your helper function to get partition keys
pKeys = makeKeyFile()

# def makePartitionFile():
#     # returns a list of split points
#     return [20,10,0]

#pFile = makePartitionFile()



# for line in sys.stdin: 
#     line = line.strip()
#     key,value = line.split('\t')

#     for idx in range(N):
#         if float(key) > pFile[idx]:
#             print(str(pKeys[idx])+"\t"+key+"\t"+value)
#             break





################# PARTITION STUFF ABOVE

# loop through lines in training data

# variables for collecting total word and document count per class
wc_0, wc_1 = 0, 0
dc_0, dc_1 = 0, 0
tab = '\t'

for line in sys.stdin:
    
    # parse input and tokenize
    #docID, _class, subject, body = line.lower().strip().split('\t')
    docID, _class, subject, body = line.lower().split('\t')
    words = re.findall(r'[a-z]+', subject + ' ' + body)
    
    # increment word and document count for proper class
    if _class == "0":
        dc_0 += 1
        #wc_0 += len(words)
    elif _class == "1":
        dc_1 += 1
        #wc_1 += len(words)

        
    # process words in document   
    for word in words: 
        pkey = pKeys[makeIndex(word)]
        
        if _class == "0":
            wc_0 += 1
            #print(f'{pkey}{tab}{word}{tab}{1},{0}')
            print(f"{pkey}" + "\t" + f"{word}" + "\t" + f"{1}" + "," + f"{0}")
        elif _class == "1":
            wc_1 += 1
            #print(f'{pkey}{tab}{word}{tab}{0},{1}')
            print(f"{pkey}" + "\t" + f"{word}" + "\t" + f"{0}" + "," + f"{1}")


# create special case for ClassPriors. Send to a single partition w/0 values. 
word = "classpriors"
pkey = pKeys[makeIndex(word)]
print(f"{pkey}" + "\t" + f"{word}" + "\t" + f"{0}" + "," + f"{0}")


# SEND WORD AND DOCUMENT COUNTS FOR BOTH TOTALS TO ALL PARTITIONS
for p in pKeys:
    #print(f'{p}\t!wc\t{wc_0},{wc_1}') 
    #print(f'{p}\t!dc\t{dc_0},{dc_1}') 

    print(f"{p}" + "\t" + "!wc" + "\t" + f"{wc_0}" + "," + f"{wc_1}")
    print(f"{p}" + "\t" + "!dc" + "\t" + f"{dc_0}" + "," + f"{dc_1}")


# WHAT I EXPECT TO OUTPUT
# pkey   word    class_0     class_1
#    A   foot      1        0
#    A   foot      0        1

# THESE GO TO ALL THE PARTITIONS
# TWC     575      897
#  DC      30       47

#print(f"{docID}\t{_class}\t{logpHam}\t{logpSpam}\t{pred_class}")



#################### (END) YOUR CODE ###################