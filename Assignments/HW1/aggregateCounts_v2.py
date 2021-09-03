#!/usr/bin/env python
"""
This script reads word counts from STDIN and aggregates
the counts for any duplicated words.

INPUT & OUTPUT FORMAT:
    word \t count
USAGE (standalone):
    python aggregateCounts_v2.py < yourCountsFile.txt

Instructions:
    For Q7 - Your solution should not use a dictionary or store anything   
             other than a single total count - just print them as soon as  
             you've added them. HINT: you've modified the framework script 
             to ensure that the input is alphabetized; how can you 
             use that to your advantage?
"""

# imports
import sys


# if you encounter a word for the first time,the total = the count for the word
# if you encounter a word after the first time, total = total + the count for the word


################# YOUR CODE HERE #################

total = 0

# stream over lines from Standard Input

last_word = ""

for line in sys.stdin:
    # extract words & counts
    word, count  = line.split()
    #print("{}\t{}".format(word, int(count))) 
    
    if last_word == "":
        last_word = word
        total = int(count)
    
    elif word != last_word: # encounter word for 1st time
        print("{}\t{}".format(last_word, total)) # print total for last_word
        # reset total and last_word to next word
        total = int(count)
        last_word = word
    else:
        total += int(count)
        
# print last word
print("{}\t{}".format(last_word, total))
    
        
        
        
################ (END) YOUR CODE #################
0