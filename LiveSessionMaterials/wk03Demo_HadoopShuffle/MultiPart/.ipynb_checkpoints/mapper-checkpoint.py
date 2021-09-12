#!/usr/bin/env python
"""
Mapper script to tokenize words from a line of text.
INPUT:
    a text file
OUTPUT:
    word \t partialCount
"""
import re
import sys

def getPartitionKey(word):
    "Helper function to assign partition key alphabetically."
    ############## YOUR CODE HERE ##############

    if word[0] < 'g':
        return 'A'
    elif word[0] < 'n':
        return 'B'
    elif word[0] < 't':
        return 'C'
    else:
        return 'D'


    ############## (END) YOUR CODE ##############
    
# initialize local aggregator for total word count
TOTAL_WORDS = 0
# read from standard input
for line in sys.stdin:
    line = line.strip()
    # tokenize
    words = re.findall(r'[a-z]+', line.lower())
    # emit words and increment total counter
    for word in words:
        TOTAL_WORDS += 1
        pkey = getPartitionKey(word)
        print(f'{pkey}\t{word}\t{1}')
        
# emit total count to each partition (note this is a partial total)
############## YOUR CODE HERE ##############

for pkey in ['A', 'B', 'C', 'D']:
    print(f'{pkey}\t!total\t{TOTAL_WORDS}')


############## (END) YOUR CODE ##############
# WHY THIS ALLOWS GLOBAL COUNTS TO BE CALCULATED:
# SAY THE MAPPERS ARE LABELED 1, 2, 3 AND 4
# (THE REDUCERS ARE A, B, C AND D TO GO ALONG W/THE PARTITION DESIGNATIONS).
# MAPPER 1 SENDS THE TOTAL WORD COUNT FOR IT'S WORDS TO PARTITIONS A, B, C AND D
# THEY'RE LABELED:
# A    !total    count_mapper_1
# B    !total    count_mapper_1
# C    !total    count_mapper_1
# D    !total    count_mapper_1

# MAPPERS 2,3 AND 4 DO THIS AS WELL. 
# IN THE REDUCE PHASE, EACH PARTITION RECEIVES THE COUNTS OF EACH OF THE MAPPERS.
# SO, FOR EXAMPLE, REDUCER C WOULD RECEIVE:

# C    !total    count_mapper_1
# C    !total    count_mapper_2
# C    !total    count_mapper_3
# C    !total    count_mapper_4

# ADDING THEM (count_mapper_1 through count_mapper_4) TOGETHER GETS US THE TOTAL WORDCOUNT. 

