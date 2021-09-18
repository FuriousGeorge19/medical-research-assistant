#!/usr/bin/env python
"""
Reducer aggregates word counts by class and emits frequencies.

INPUT:
    partitionKey \t word \t class0_partialCount,class1_partialCount      
OUTPUT:
    word, word_count_class_0, word_count_class_1, conditional_prob_class_0, conditional_prob_class_1
    
Instructions:
    Again, you are free to design a solution however you see 
    fit as long as your final model meets our required format
    for the inference job we designed in Question 8. Please
    comment your code clearly and concisely.
    
    A few reminders: 
    1) Don't forget to emit Class Priors (with the right key).
    2) In python2: 3/4 = 0 and 3/float(4) = 0.75
"""
##################### YOUR CODE HERE ####################
# INPUT LOOKS LIKE
# P0  chinese   1,0


## WHAT DO I NEED TO DO
# PRODUCE A FILE THAT LOOKS LIKE THIS:
# beijing	0.0,1.0,0.111111111111,0.142857142857
#chinese	1.0,5.0,0.222222222222,0.428571428571
# ...
# ClassPriors	1.0,3.0,0.25,0.75
# TO DO THIS:
# CASES FOR TOTALS OF !wc and !dc
# ASSIGN TO VARS FOR LATER USE
# FOR WORDS: COUNT _0 AND _1 INSTANCES
# FOR WORD FREQUENCY:
#   COUNT C_0 & C_1 FOR EACH WORD
#   AFTER WCOUNT COMPLETE, DIVIDE BY TOTAL COUNT FOR EACH CLASS
#   PRINT TO OUTPUT 
# AFTER FINISHING, USE DOC COUNTS TO WRITE CLASS PRIORS TO OUTPUT

import sys
import re

# initialize trackers
cur_word = None
# counts for current words
word_0, word_1 = 0, 0
# class word count totals from summing !wc, for denominator of frequencies
wc_0, wc_1 = 0, 0
# document count totals for producing class priors
dc_0, dc_1 = 0, 0

# read input key-value pairs from standard input
for line in sys.stdin:

    
    ########## UNCOMMENT & MODIFY AS NEEDED BELOW #########
    # key is the next word read
    
    pkey, key, payload = line.lower().strip().split('\t')
    # make sure to convert string payload to integers. There are word counts for
    # the next word
    c_0, c_1 = map(int, payload.split(','))

    # sys.stderr.write(f'reporter:counter:MyCounters,{part},1\n')  
    
    # tally counts from current key                
    if key == cur_word:                             
        word_0, word_1 =  word_0 + c_0, word_1 + c_1
    
    # if new key
    else:                                           
        # store word count total                    
        if key == '!wc':                    
            wc_0, wc_1 = wc_0 + c_0,  wc_1 + c_1
        
        if key == '!dc':
            dc_0, dc_1 = dc_0 + c_0,  dc_1 + c_1

        if cur_word == "!dc" and key != "!dc":
            dc_0, dc_1 = word_0, word_1

        if cur_word == "!wc" and key != "!wc":
            wc_0, wc_1 = word_0, word_1
            
        if cur_word == "classpriors" and key != "classpriors":
            print(f'ClassPriors\t{dc_0},{dc_1},{dc_0/float(dc_0 + dc_1)},{dc_1/float(dc_0 + dc_1)}')       


        # emit word frequency                   
        if cur_word and cur_word != '!wc' and cur_word != '!dc' and cur_word != "classpriors":       
            print(f'{cur_word}\t{word_0},{word_1},{word_0/float(wc_0)},{word_1/float(wc_1)}') 

        # and start a new tally                     
        cur_word, word_0, word_1  = key, c_0, c_1      
                                                    
## don't forget the last record!     

print(f'{cur_word}\t{word_0},{word_1},{word_0/float(wc_0)},{word_1/float(wc_1)}') 

#print(f'ClassPriors\t{dc_0},{dc_1},{dc_0/float(dc_0 + dc_1)},{dc_1/float(dc_0 + dc_1)}')         






























##################### (END) CODE HERE ####################