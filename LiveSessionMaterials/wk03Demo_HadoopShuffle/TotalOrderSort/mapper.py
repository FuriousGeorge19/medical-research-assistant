#!/usr/bin/env python
"""
Mapper to assign a custom partition key based on value.
INPUT:
    word \t relative frequency
OUTPUT:
    partitionKey \t word \t relative-frequency
"""
import numpy as np
import sys
from operator import itemgetter
import os.path

# helper function
def getPartitionsFromFile(fpath='partitions.txt'):
    """
    Args:   partition file path
    Returns:    partition_keys (sorted list of strings)
                partition_values (descending list of floats)
                
    NOTE 1: make sure the partition file gets passed into Hadoop
    """
    # load in the partition values from file
    assert os.path.isfile(fpath), 'ERROR with partition file'
    with open(fpath,'r') as f:
        vals = f.read()
    partition_cuts = sorted([float(v) for v in vals.split(',')], reverse=True)
    # partition_cuts are the values we want to use to split the data between partitions
    # for percentiles, for example, we might use 0.9, 0.8,..., 0.1, 0.0
    # these are in the file fpath
    
    
    # use the first N uppercase letters as custom partition keys
    N = len(partition_cuts)
    KEYS = list(map(chr, range(ord('A'), ord('Z')+1)))[:N]
    partition_keys = sorted(KEYS)

    return partition_keys, partition_cuts

    # the use of capital letters for partition keys is somewhat arbitrary, but is simple
    # and probably better than a lot of alternatives

# call your helper function to get partition keys & cutpoints
pKeys, pCuts = getPartitionsFromFile()

# process the input line by line
for line in sys.stdin: 
    word, freq = line.split() 
    
    # prepend the approriate partition key 
    for key,cutpoint in zip(pKeys,pCuts):
        if float(freq) > cutpoint:
            print(f"{key}\t{word}\t{freq}") 
            break                                                           

# NOTHING I'VE READ IN THE MAPPER SEEMS TO MAKE USE OF THE HASH FUNCTION
# THE MAPPER SEEMS TO JUST ASSIGN THE RIGHT NUMBER OF KEYS GIVEN THE NUMBER OF
# DESIRED CUTPOINTS

    
    
    
    
