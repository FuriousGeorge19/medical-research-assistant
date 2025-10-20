#!/usr/bin/env python
"""





Mapper script to emit counts for upper and lower case words
INPUT:
    a text file
OUTPUT:
    upper \t 1
    lower \t 1
"""
import re
import sys

# read from standard input
for line in sys.stdin:
    line = line.strip()
    
    for word in line.split():
        # emit 'upper' or 'lower' as appropriate
        # uses first letter to determine case of word
        if word[0].isupper():
            print(f"upper\t{1}")
        ############ YOUR CODE HERE #########
        elif word[0].islower():
            print(f"lower\t{1}")   

        ############ (END) YOUR CODE #########