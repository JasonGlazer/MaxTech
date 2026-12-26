# Copyright (c) 2015, Jason Glazer
# All rights reserved.
# 
# Redistribution and use in source and binary forms, with or
# without modification, are permitted provided that the
# following conditions are met:
# 
# 1. Redistributions of source code must retain the above
# copyright notice, this list of conditions and the following
# disclaimer.
# 
# 2. Redistributions in binary form must reproduce the above 
# copyright notice, this list of conditions and the following 
# disclaimer in the documentation and/or other materials 
# provided with the distribution.
# 
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND
# CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES,
# INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF
# MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE
# DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR
# CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL,
# SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT
# NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES;
# LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION)
# HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR
# OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS
# SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

import sys
import os
import string

def epErrIncProc(argv=None):
    numBase = 0
    numMod = 0
    origMsg = ''
    if argv == None:
        argv = sys.argv
    if len(argv) == 4:
        [progName, baseErrFileName, modErrFileName,errSummaryFile] = argv
    else:
         sys.exit(1)
    if not os.path.exists(baseErrFileName):
        print "Base err file not found: ", baseErrFileName
        sys.exit(2)
    if not os.path.exists(modErrFileName):
        print "Mod err file not found: ", modErrFileName
        sys.exit(2)
    # get results for each file
    with open(baseErrFileName, 'rb') as f:
        lines = f.readlines()
        baseErrCountByErrSig, baseMsgBySig =  getErrCounts(lines)
    with open(modErrFileName, 'rb') as f:
        lines = f.readlines()
        modErrCountsByErrSig, modMsgBySig =  getErrCounts(lines)
    # find unique keys from both dictionaries of results
    uniqueSigs = baseErrCountByErrSig.keys()
    for sig in modErrCountsByErrSig.keys():
        if sig not in uniqueSigs:
            uniqueSigs.append(sig)
    # loop through all the keys and report results if higher count in mod file
    with open(errSummaryFile, 'ab') as outFile:
        outFile.write('============================================================================================================\n')
        outFile.write('Base: ' + baseErrFileName + '\n')
        outFile.write('Mod:  ' + modErrFileName + '\n\n')
        for sig in uniqueSigs:
            if sig in baseErrCountByErrSig.keys():
                numBase = baseErrCountByErrSig[sig]
            else:
                numBase = 0
            if sig in modErrCountsByErrSig.keys():
                numMod = modErrCountsByErrSig[sig]
            else:
                numMod = 0
            if sig in modMsgBySig.keys():
                origMsg = modMsgBySig[sig]
            elif sig in baseMsgBySig.keys():
                origMsg = baseMsgBySig[sig]
            else:
                origMsg = sig
            if numMod > numBase:
                outFile.write("{:04d}  {:04d}  {}\n".format(numBase,numMod,origMsg))

def getErrCounts(errFileLines):
    sigCnts = {}
    msgs = []
    msg = ''
    origMsgBySig = {}
    keepStrings = ['Warning','Error','Sever','Fatal']
    # combine continuation lines with first line of each message
    for line in errFileLines:
        categoryString = line[:18]
        if any(kp in categoryString for kp in keepStrings):
            if len(msg) > 0:
                msgs.append(msg)
            msg = line.strip()
            #print msg
        elif '~~~' in categoryString:
            msg = msg + line.strip()
        else:
            if len(msg) > 0:
                msgs.append(msg)
            msg = ''
    #process last line
    if len(msg) > 0:
        msgs.append(msg)
    # now go through each message and look for signatures
    for msg in msgs:
        sig = findSignature(msg)
        origMsgBySig[sig] = msg
        if sig in sigCnts.keys():
            sigCnts[sig] += 1
        else:
            sigCnts[sig] = 1
    return sigCnts,origMsgBySig

def findSignature(errmessage):
    #print
    #print errmessage
    # a message signature is an error or warning or fatal message that has zone/object names and specific numbers removed
    # it is assumed that zone/object names are in all caps while the remaining
    puncs = [':','=','"',',',';','*','.','-','~']
    for punc in puncs:
        errmessage = errmessage.replace(punc,' ')
        #print punc, errmessage
    pieces = errmessage.split()
    nonUpperPieces = []
    for piece in pieces:
        if not (is_number(piece) or piece.upper() == piece):
            nonUpperPieces.append(piece)
    msgSig = ' '.join(nonUpperPieces)
    #print msgSig
    return msgSig

def is_number(s): # used by IL05
    try:
        float(s)
        return True
    except ValueError:
        return False

if __name__ == "__main__":
    sys.exit(epErrIncProc())
