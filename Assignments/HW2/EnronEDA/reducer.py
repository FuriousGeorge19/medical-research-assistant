#!/usr/bin/env python
"""
Reducer takes words with their class and partial counts and computes totals.
INPUT:
    word \t class \t partialCount 
OUTPUT:
    word \t class \t totalCount  
"""
import re
import sys

# initialize trackers
current_word = None
spam_count, ham_count = 0,0

# read from standard input
for line in sys.stdin:
    # parse input
    word, is_spam, count = line.split('\t')
    is_spam = bool(int(is_spam))
    count = int(count)
    
############ YOUR CODE HERE #########

 # increment if no change in word
    if word == current_word: 
        if is_spam:    
            spam_count += count
        else:
            ham_count += count    
      
    else:
       
        # on new word (and checking not None), print result last word
        # for both spam and ham
        if current_word:         
            print(f'{current_word}\t{0}\t{ham_count}')
            print(f'{current_word}\t{1}\t{spam_count}')
            
        # assign new current_word
        current_word = word
         
        # initialize counts for next word
        if is_spam:
            spam_count, ham_count = count, 0
        else:
            spam_count, ham_count = 0, count
            

    
# # print records for last word
print(f'{current_word}\t{0}\t{ham_count}')
print(f'{current_word}\t{1}\t{spam_count}')




############ (END) YOUR CODE #########