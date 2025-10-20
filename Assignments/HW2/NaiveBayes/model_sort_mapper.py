#!/usr/bin/env python
"""
Mapper to help partition our model file based
on the conditional probability in Spam & Ham
Since the class prior probabilities will be highest,
and we don't care about them for this task,
we'll omit them from the mapper output.
INPUT:
    word \t hamCount,spamCount,pHam,pSpam
OUTPUT:
    word \t hamCount,spamCount,pHam,pSpam \t maxClass \t maxClassProbabilty
"""
import sys
for line in sys.stdin:
    word, payload = line.split()
    ham_cProb, spam_cProb = payload.strip().split(',')[2:]

    ham_cProb = float(ham_cProb)
    spam_cProb = float(spam_cProb)

    if word != "ClassPriors":
        print(f"{word}\t{payload}\tham\t{ham_cProb:.12f}")
        print(f"{word}\t{payload}\tspam\t{spam_cProb:.12f}")
