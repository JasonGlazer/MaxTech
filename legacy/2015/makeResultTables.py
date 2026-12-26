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
# 
import glob
import csv
import os


bldgCodes = [    'ApartmentHighRise',
                 'ApartmentMidRise',
                 'Hospital',
                 'HotelLarge',
                 'HotelSmall',
                 'OfficeLarge',
                 'OfficeMedium',
                 'OfficeSmall',
                 'OutPatientHealthCare',
                 'RestaurantFastFood',
                 'RestaurantSitDown',
                 'RetailStandalone',
                 'RetailStripmall',
                 'SchoolPrimary',
                 'SchoolSecondary',
                 'Warehouse' ]

cityCodes =    ['Albuquerque',
                'Baltimore',
                'Boise',
                'Burlington',
                'Chicago',
                'Duluth',
                'El_Paso',
                'Fairbanks',
                'Helena',
                'Houston',
                'Memphis',
                'Miami',
                'Phoenix',
                'Riyadh',
                'Salem',
                'San_Francisco',
                'Vancouver']

cityCodesClimateOrder = [
            'Miami',
            'Riyadh',
            'Houston',
            'Phoenix',
            'Memphis',
            'El_Paso',
            'San_Francisco',
            'Baltimore',
            'Albuquerque',
            'Salem',
            'Chicago',
            'Boise',
            'Vancouver',
            'Burlington',
            'Helena',
            'Duluth',
            'Fairbanks',
            ]


cityToCZdict = {'Albuquerque':'4B',
            'Baltimore':'4A',
            'Boise':'5B',
            'Burlington':'6A',
            'Chicago':'5A',
            'Duluth':'7',
            'El_Paso':'3B',
            'Fairbanks':'8',
            'Helena':'6B',
            'Houston':'2A',
            'Memphis':'3A',
            'Miami':'1A',
            'Phoenix':'2B',
            'Riyadh':'1B',
            'Salem':'4C',
            'San_Francisco':'3C',
            'Vancouver':'5C'}

extractColumnNames = [
                                'TotalSiteEnergyPerCondArea',
                                'TotalSourceEnergyPerCondArea',
                                'TotalSiteEnergy',
                                'TotalSourceEnergy',
                                'BldgAreaABUPS',
                                'ElecHeatABUPS',
                                'ElecCoolABUPS',
                                'ElecIntLtABUPS',
                                'ElecExtLtABUPS',
                                'ElecIntEqABUPS',
                                'ElecExtEqABUPS',
                                'ElecFanABUPS',
                                'ElecPumpABUPS',
                                'ElecHtRejABUPS',
                                'ElecHumidABUPS',
                                'ElecHtRecABUPS',
                                'ElecWatSysABUPS',
                                'ElecRefrigABUPS',
                                'ElecTotalABUPS',
                                'GasHeatABUPS',
                                'GasIntEqABUPS',
                                'GasWatSysABUPS',
                                'GasTotalABUPS',
                                'ElecDemHeatDEUCSS',
                                'ElecDemCoolDEUCS',
                                'ElecDemIntLtDEUCS',
                                'ElecDemExtLtDEUCS',
                                'ElecDemIntEqDEUCS',
                                'ElecDemExtEqDEUCS',
                                'ElecDemFanDEUCS',
                                'ElecDemPumpDEUCS',
                                'ElecDemHtRejDEUCS',
                                'ElecDemHumidDEUCS',
                                'ElecDemHtRecDEUCS',
                                'ElecDemWatSysDEUCS',
                                'ElecDemRefrigDEUCS',
                                'ElecDemTotalDEUCS',
                                'TimeNotASH55SumWint',
                                'TimeSetPtNotMetOccHeat',
                                'TimeSetPtNotMetOccCool',
                                'NetCondAreaABUPS',
                                ]



def getWeighting(bldgCode, cityCode):
    weightDict = {
        'OfficeLarge':{'1A':0.00101761,'2B':0.00060748,'2A':0.00325705,'3B':0.00284646,'3C':0.00116655,'3A':0.00444949,'4B':0,'4C':0.00153712,'4A':0.01131867,'5B':0.00121002,'5A':0.00442227,'6B':0,'6A':0.00133128,'7':0.00010793,'8':0,},
        'OfficeMedium':{'1A':0.0012944,'2B':0.00291991,'2A':0.00812552,'3B':0.0071509,'3C':0.00135826,'3A':0.00765711,'4B':0.00036405,'4C':0.00195817,'4A':0.0118972,'5B':0.00342015,'5A':0.01059517,'6B':0.00034828,'6A':0.00298425,'7':0.00032972,'8':0.00006835,},
        'OfficeSmall':{'1A':0.00083923,'2B':0.00289172,'2A':0.01063866,'3B':0.00474758,'3C':0.00077715,'3A':0.00962678,'4B':0.00047326,'4C':0.00122519,'4A':0.00935635,'5B':0.00321771,'5A':0.00919831,'6B':0.00030208,'6A':0.0024117,'7':0.00032336,'8':0.00004685,},
        'RetailStandalone':{'1A':0.00224282,'2B':0.00506554,'2A':0.02220115,'3B':0.01250314,'3C':0.00191161,'3A':0.02385587,'4B':0.00119127,'4C':0.00428317,'4A':0.0254542,'5B':0.00792312,'5A':0.03429445,'6B':0.00091182,'6A':0.0094823,'7':0.00108531,'8':0.00013606,},
        'RetailStripmall':{'1A':0.00137448,'2B':0.00253502,'2A':0.00990651,'3B':0.00625515,'3C':0.00103348,'3A':0.01020601,'4B':0.00022522,'4C':0.0010672,'4A':0.01008229,'5B':0.00201256,'5A':0.01022697,'6B':0.00015982,'6A':0.00152644,'7':0.00006859,'8':0.00001342,},
        'SchoolPrimary':{'1A':0.00063682,'2B':0.00164292,'2A':0.00933381,'3B':0.00446163,'3C':0.00047594,'3A':0.00944424,'4B':0.00030081,'4C':0.00093634,'4A':0.00894891,'5B':0.00223613,'5A':0.00920177,'6B':0.00037467,'6A':0.00168077,'7':0.00023297,'8':0.00003303,},
        'SchoolSecondary':{'1A':0.00160207,'2B':0.00229563,'2A':0.01522578,'3B':0.00819118,'3C':0.00109486,'3A':0.01893084,'4B':0.00063246,'4C':0.00242567,'4A':0.02013011,'5B':0.00437715,'5A':0.02281592,'6B':0.00085953,'6A':0.00415257,'7':0.00075333,'8':0.0001235,},
        'Hospital':{'1A':0.00040345,'2B':0.0009577,'2A':0.00478744,'3B':0.0027254,'3C':0.00039057,'3A':0.00467786,'4B':0.00022267,'4C':0.00105871,'4A':0.0061544,'5B':0.00218369,'5A':0.0081205,'6B':0.0002368,'6A':0.00221132,'7':0.0003371,'8':0.00001318,},
        'OutPatientHealthCare':{'1A':0.00037245,'2B':0.00134177,'2A':0.00567408,'3B':0.00274802,'3C':0.00061206,'3A':0.00581168,'4B':0.00023238,'4C':0.00180867,'4A':0.00817765,'5B':0.00217751,'5A':0.01058308,'6B':0.0003328,'6A':0.00342417,'7':0.00038959,'8':0.00002059,},
        'RestaurantSitDown':{'1A':0.00009028,'2B':0.00024555,'2A':0.00105567,'3B':0.00047461,'3C':0.0000576,'3A':0.00111265,'4B':0.00005815,'4C':0.00010213,'4A':0.00127146,'5B':0.0003105,'5A':0.00143064,'6B':0.00004001,'6A':0.00031015,'7':0.00003664,'8':0.00000138,},
        'RestaurantFastFood':{'1A':0.00007808,'2B':0.000203,'2A':0.00091604,'3B':0.00063151,'3C':0.00006913,'3A':0.00101793,'4B':0.00005326,'4C':0.0001431,'4A':0.00088979,'5B':0.00025652,'5A':0.00128488,'6B':0.00003094,'6A':0.00025365,'7':0.0000357,'8':0.00000221,},
        'HotelLarge':{'1A':0.00108724,'2B':0.00124907,'2A':0.00620804,'3B':0.00792806,'3C':0.00105583,'3A':0.00635127,'4B':0.00037009,'4C':0.00122522,'4A':0.00958376,'5B':0.00199696,'5A':0.0091916,'6B':0.00057689,'6A':0.00226623,'7':0.000383,'8':0.00003579,},
        'HotelSmall':{'1A':0.00010196,'2B':0.00029809,'2A':0.00287671,'3B':0.0011371,'3C':0.00021753,'3A':0.00267717,'4B':0.00020317,'4C':0.00039252,'4A':0.00314534,'5B':0.00089367,'5A':0.00364509,'6B':0.00030797,'6A':0.00106588,'7':0.00020489,'8':0.00003877,},
        'Warehouse':{'1A':0.00349254,'2B':0.00580426,'2A':0.02590488,'3B':0.0229823,'3C':0.00153768,'3A':0.02966371,'4B':0.0006784,'4C':0.00435497,'4A':0.02445763,'5B':0.00688332,'5A':0.03579664,'6B':0.00048986,'6A':0.00465877,'7':0.00043114,'8':0.00002208,},
        'ApartmentHighRise':{'1A':0.01521372,'2B':0.00076261,'2A':0.01511795,'3B':0.00740634,'3C':0.00173157,'3A':0.00651882,'4B':0,'4C':0.00357872,'4A':0.0250584,'5B':0.00115359,'5A':0.01163252,'6B':0.00016052,'6A':0.00124612,'7':0.00008417,'8':0,},
        'ApartmentMidRise':{'1A':0.00256912,'2B':0.00093374,'2A':0.01093724,'3B':0.00862079,'3C':0.0026047,'3A':0.00824997,'4B':0.00021923,'4C':0.00370957,'4A':0.01693876,'5B':0.0031841,'5A':0.01121783,'6B':0.00056286,'6A':0.00313319,'7':0.00032464,'8':0,},
            }
    climateZone = cityToCZdict[cityCode]
    buildDict = weightDict[bldgCode]
    if climateZone in buildDict:
        weight = buildDict[climateZone]
    else:
        weight = 0.0
    #print 'Weighting for {} in {}({}) is {}'.format(bldgCode, cityCode, climateZone, weight)
    return weight

def gatherDataNationalWeightTable(columnHeaders):
    fullResultFileNames = glob.glob('*-fullResults.csv')
    selectResultsFileNames = glob.glob('*-selectResults.csv')
    tableDict = {}
    for selectResultsFileName in selectResultsFileNames:
        pieces = selectResultsFileName.split('-')
        if len(pieces) == 3:
            curCity = pieces[1]
            curBldg = pieces[0]
            #print curCity, curBldg
            with open(selectResultsFileName, 'rb') as f:
                reader = csv.DictReader(f)
                fileRows = []
                # need to store the entire file in list because iterating multiple times through it
                for row in reader:
                    fileRows.append(row)
                for columnHeader in columnHeaders:
                    origStr = ''
                    baseStr = ''
                    selectStr = ''
                    for row in fileRows:
                        if 'optID' in row:
                            if row['optID'] == 'orig':
                                origStr = row[columnHeader]
                        if 'recordType' in row:
                            if row['recordType'] == 'base':
                                baseStr = row[columnHeader]
                            elif row['recordType'] == 'select':
                                selectStr = row[columnHeader]
                    colCityBldg = (columnHeader,curCity,curBldg)
                    tableDict[colCityBldg] = [origStr,baseStr,selectStr]
    return tableDict

def createNationalWeightTable():
    subtables = ['Original',
                 'Base',
                 'Orig to Base Percent Change',
                 'Selected',
                 'Base to Selected Percent Change']
    #print tableDict
    with open('0resultTablesNationalWeighted.csv', 'wb') as f:
        writer = csv.writer(f)
        # first create table of weights
        titlerow = ['Weighting' , ]
        writer.writerow(titlerow)
        headers = ['','','building',]
        headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodes])
        headers.append('WeightByBuilding')
        writer.writerow(headers)
        columnTotalWeight = {c:0.0 for c in cityCodes} #initialize column total weight to zero
        grandTotalWeight = 0.0
        for bldgCode in bldgCodes:
            rowout = ['','',bldgCode,]
            rowTotalWeight = 0
            for cityCode in cityCodes:
                curWeight = getWeighting(bldgCode,cityCode)
                rowout.append(curWeight)
                rowTotalWeight = rowTotalWeight + curWeight
                columnTotalWeight[cityCode] = columnTotalWeight[cityCode] + curWeight
                grandTotalWeight = grandTotalWeight + curWeight
            rowout.append(rowTotalWeight)
            writer.writerow(rowout)
        rowout = ['','','WeightByCity',]
        rowout.extend([columnTotalWeight[c] for c in cityCodes])
        rowout.append(grandTotalWeight)
        writer.writerow(rowout)
        blankrow = ['',]
        writer.writerow(blankrow)
        #now work on results tables
        rawResultDict = gatherDataNationalWeightTable(extractColumnNames)
        for extractColumnName in extractColumnNames:
            if ('Elec' in extractColumnName or 'Gas' in extractColumnName) and 'ABUPS' in extractColumnName:
                makePerCondArea = True
            else:
                makePerCondArea = False
            for i, subtable in enumerate(subtables):
                if makePerCondArea:
                    titlerow = [extractColumnName + '-PerCondArea', subtable,]
                else:
                    titlerow = [extractColumnName , subtable,]
                writer.writerow(titlerow)
                headers = ['','','building',]
                headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodes])
                headers.append('WeightByBuilding')
                writer.writerow(headers)
                columnWeightedSumA = {c:0.0 for c in cityCodes}
                columnWeightedSumB = {c:0.0 for c in cityCodes}
                columnWeightDenominator = {c:0.0 for c in cityCodes}
                grandTotalWeightSumA = 0.0
                grandTotalWeightSumB = 0.0
                grandTotalWeightDenominator = 0.0
                for bldgCode in bldgCodes:
                    rowout = ['','',bldgCode,]
                    rowWeightSumA = 0.0
                    rowWeightSumB = 0.0
                    rowWeightDenominator = 0.0
                    for cityCode in cityCodes:
                        curWeight = getWeighting(bldgCode,cityCode)
                        colCityBldg = (extractColumnName,cityCode,bldgCode)
                        # get conditioned area
                        [origStr,baseStr,selStr] = rawResultDict[('NetCondAreaABUPS',cityCode,bldgCode)]
                        condAreaVal = float(baseStr)
                        if makePerCondArea:
                            areaDivider = condAreaVal
                        else:
                            areaDivider = 1.
                        valueToWeightA = 0.0
                        valueToWeightB = 0.0
                        if colCityBldg in rawResultDict:
                            [origStr,baseStr,selStr] = rawResultDict[colCityBldg]
                            if i == 0: #Original
                                if is_number(origStr):
                                    origVal = float(origStr)/areaDivider
                                    rowout.append(origVal)
                                    valueToWeightA = origVal
                                else:
                                    rowout.append(origStr)
                            elif i == 1: #Base
                                if is_number(baseStr):
                                    baseVal = float(baseStr)/areaDivider
                                    rowout.append(baseVal)
                                    valueToWeightA = baseVal
                                else:
                                    rowout.append(baseStr)
                            elif i == 2: #Orig to Base Percent Change
                                if is_number(baseStr):
                                    baseVal = float(baseStr)/areaDivider
                                else:
                                    baseVal = 0.0
                                if is_number(origStr):
                                    origVal = float(origStr)/areaDivider
                                else:
                                    origVal = 0.0
                                if origVal != 0.0:
                                    cellValue = 100.0 * (baseVal - origVal) / origVal
                                    valueToWeightA = baseVal
                                    valueToWeightB = origVal
                                    rowout.append("{0:.2f}%".format(cellValue))
                                else:
                                    rowout.append('')
                            elif i == 3: # Selected
                                if is_number(selStr):
                                    selVal = float(selStr)/areaDivider
                                    rowout.append(selVal)
                                    valueToWeightA = selVal
                                else:
                                    rowout.append(selStr)
                            elif i == 4: #Base to Selected Percent Change
                                if is_number(baseStr):
                                    baseVal = float(baseStr)/areaDivider
                                else:
                                    baseVal = 0.0
                                if is_number(selStr):
                                    selVal = float(selStr)/areaDivider
                                else:
                                    selVal = 0.0
                                if baseVal != 0.0:
                                    cellValue = 100.0 * (selVal - baseVal) / baseVal
                                    valueToWeightA = selVal
                                    valueToWeightB = baseVal
                                    rowout.append("{0:.2f}%".format(cellValue))
                                else:
                                    rowout.append('')
                            else:
                                rowout.append('err')
                        else:
                            rowout.append('')
                        if valueToWeightA != 0.0:
                            curWeight = getWeighting(bldgCode,cityCode)
                            weightedValueA = valueToWeightA * curWeight
                            weightedValueB = valueToWeightB * curWeight
                            # apply the weighted values to the row, column, and grand total sums
                            rowWeightSumA = rowWeightSumA + weightedValueA
                            rowWeightSumB = rowWeightSumB + weightedValueB
                            columnWeightedSumA[cityCode] = columnWeightedSumA[cityCode] + weightedValueA
                            columnWeightedSumB[cityCode] = columnWeightedSumB[cityCode] + weightedValueB
                            grandTotalWeightSumA =  grandTotalWeightSumA + weightedValueA
                            grandTotalWeightSumB =  grandTotalWeightSumB + weightedValueB
                            # add the weight to the row, column, and grand total denominator. This will mean that averages are only for non-zero values
                            rowWeightDenominator = rowWeightDenominator + curWeight
                            columnWeightDenominator[cityCode] = columnWeightDenominator[cityCode] + curWeight
                            grandTotalWeightDenominator = grandTotalWeightDenominator + curWeight
                    if rowWeightDenominator > 0.0:
                        if i == 2 or i == 4:
                            weightedSumA = rowWeightSumA/rowWeightDenominator
                            weightedSumB = rowWeightSumB/rowWeightDenominator
                            if weightedSumB != 0.0:
                                weightedPerc = 100.0 * (weightedSumA - weightedSumB)/weightedSumB
                                rowout.append("{0:.2f}%".format(weightedPerc))
                            else:
                                rowout.append(0.0)
                        else:
                            weightedSumA = rowWeightSumA/rowWeightDenominator
                            rowout.append(weightedSumA)
                    else:
                        rowout.append(0.0)
                    writer.writerow(rowout)
                rowout = ['','','WeightByCity',]
                for cityCode in cityCodes:
                    if columnWeightDenominator[cityCode] > 0.0:
                        if i == 2 or i == 4:
                            weightedSumA = columnWeightedSumA[cityCode]/columnWeightDenominator[cityCode]
                            weightedSumB = columnWeightedSumB[cityCode]/columnWeightDenominator[cityCode]
                            if weightedSumB != 0.0:
                                weightedPerc = 100.0 * (weightedSumA - weightedSumB)/weightedSumB
                                rowout.append("{0:.2f}%".format(weightedPerc))
                            else:
                                rowout.append(0.0)
                        else:
                            weightedSumA = columnWeightedSumA[cityCode]  / columnWeightDenominator[cityCode]
                            rowout.append(weightedSumA)
                    else:
                        rowout.append(0.0)
                if grandTotalWeightDenominator > 0.0:
                    if i == 2 or i == 4:
                        weightedSumA = grandTotalWeightSumA/grandTotalWeightDenominator
                        weightedSumB = grandTotalWeightSumB/grandTotalWeightDenominator
                        if weightedSumB != 0.0:
                            weightedPerc = 100.0 * (weightedSumA - weightedSumB)/weightedSumB
                            rowout.append("{0:.2f}%".format(weightedPerc))
                        else:
                            rowout.append(0.0)
                    else:
                        weightedSumA = grandTotalWeightSumA / grandTotalWeightDenominator
                        rowout.append(weightedSumA)
                else:
                    rowout.append(0.0)
                writer.writerow(rowout)
                blankrow = ['',]
                writer.writerow(blankrow)
    return

def createSavingsSelectedMeasures():
    genericCreateSavingsMeasures('0resultTablesSelectedMeasures.csv','selectResults','select')

def createSavingsAllMeasures():
    genericCreateSavingsMeasures('0resultTablesAllMeasures.csv','fullResults','measure')

def genericCreateSavingsMeasures(outFile,inFileTag,recordTypeName):
    headerRow = []
    with open(outFile, 'wb') as f:
        writer = csv.writer(f)
        # first create table of weights
        for bldgCode in bldgCodes:
            for cityCode in cityCodes:
                baseVals = {}
                titlerow = [bldgCode ,cityCode ]
                writer.writerow(titlerow)
                selectResultsFileName = '{}-{}-{}.csv'.format(bldgCode,cityCode,inFileTag)
                headerRow = ['','', 'Measure', 'MeasureOption']
                for c in extractColumnNames:
                    headerRow.append(c)
                    headerRow.append(c + '_%change')
                writer.writerow(headerRow)
                if os.path.exists(selectResultsFileName):
                    with open(selectResultsFileName, 'rb') as f:
                        reader = csv.DictReader(f)
                        for row in reader:
                            if row['optID'] == 'Trnsfrmr':
                                rowout = ['','', 'Baseline', '']
                                for col in extractColumnNames:
                                    curValStr = row[col]
                                    if is_number(curValStr):
                                        curVal = float(curValStr)
                                    else:
                                        curVal = 0.0
                                    baseVals[col] = curVal
                                    rowout.append(curVal)
                                    rowout.append('')
                                writer.writerow(rowout)
                            elif row['recordType'] == recordTypeName:
                                rowout = ['','']
                                rowout.append(row['ID'])
                                rowout.append(row['optID'])
                                for col in extractColumnNames:
                                    curValStr = row[col]
                                    if is_number(curValStr):
                                        curVal = float(curValStr)
                                    else:
                                        curVal = 0.0
                                    rowout.append(curVal)
                                    if col in baseVals:
                                        if baseVals[col] != 0.0:
                                            percChange = 100* (curVal - baseVals[col]) / baseVals[col]
                                            rowout.append("{0:.2f}%".format(percChange))
                                        else:
                                            rowout.append('')
                                    else:
                                        rowout.append('')
                                writer.writerow(rowout)
                        blankrow = ['',]
                        writer.writerow(blankrow)

def makeListOfMeasureIDs():
    fullResultFileNames = glob.glob('*-fullResults.csv')
    listOfIds = []
    for fullResultFileName in fullResultFileNames:
        pieces = fullResultFileName.split('-')
        if len(pieces) == 3:
            curCity = pieces[1]
            curBldg = pieces[0]
            #print curCity, curBldg
            with open(fullResultFileName, 'rb') as f:
                reader = csv.DictReader(f)
                fileRows = []
                # need to store the entire file in list because iterating multiple times through it
                for row in reader:
                    if row['optID']:
                        idOptId = '{}-{}'.format(row['ID'],row['optID'])
                    else:
                        idOptId = row['ID']
                    if idOptId not in listOfIds:
                        listOfIds.append(idOptId)
    #print listOfIds
    return listOfIds

def createMeasureChangeByCityBldg(measIDs):
    rawResultDict = {}
    fullResultFileNames = glob.glob('*-fullResults.csv')
    usedMeasIDs = measIDs[1:] #base-orig
    for fullResultFileName in fullResultFileNames:
        pieces = fullResultFileName.split('-')
        if len(pieces) == 3:
            curCity = pieces[1]
            curBldg = pieces[0]
            #print curCity, curBldg
            with open(fullResultFileName, 'rb') as f:
                reader = csv.DictReader(f)
                basis= {}
                baseOrigFound = False
                for row in reader:
                    if row['optID']:
                        curIdOptId = '{}-{}'.format(row['ID'],row['optID'])
                    else:
                        curIdOptId = row['ID']
                    if curIdOptId not in measIDs:
                        print "found measure ID not in list", curIdOptId
                    if baseOrigFound and (row['recordType'] ==  'base' or row['recordType'] ==  'measure'):
                        for c in extractColumnNames:
                            optColCityBldg = (curIdOptId,c,curCity,curBldg)
                            rawResultDict[optColCityBldg] = [basis[c],row[c]] # store the basis and the "modified" value for that measure or baseline
                    if curIdOptId == 'BASE-orig':
                        baseOrigFound = True
                    if baseOrigFound and (row['recordType'] ==  'base' or row['recordType'] ==  'select'):
                        # set a new basis
                        for c in extractColumnNames:
                            basis[c] = row[c]
    #now that the data has all been collected, create tables
    with open('0resultMeasureChangeByCityBldg.csv', 'wb') as f:
        writer = csv.writer(f)
        for outVar in extractColumnNames:
            titlerow = [outVar,]
            writer.writerow(titlerow)
            for meas in usedMeasIDs:
                titlerow = ['' , meas,'PercentChange','']
                titlerow.extend(['' for c in cityCodesClimateOrder])
                titlerow.extend(['','','','AbsoluteDifference'])
                titlerow.extend(['' for c in cityCodesClimateOrder])
                titlerow.extend(['','','','Basis'])
                titlerow.extend(['' for c in cityCodesClimateOrder])
                titlerow.extend(['','','','Mod'])
                titlerow.extend(['' for c in cityCodesClimateOrder])
                titlerow.extend(['','','','PercentChangeWithWeights'])
                writer.writerow(titlerow)
                headers = ['','','building',]
                headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodesClimateOrder])
                headers.append('SimpleAverage')
                headers.extend(['','','','building'])
                headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodesClimateOrder])
                headers.extend(['','','','building'])
                headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodesClimateOrder])
                headers.extend(['','','','building'])
                headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodesClimateOrder])
                headers.extend(['','','','building'])
                headers.extend(['{}({})'.format(c,cityToCZdict[c]) for c in cityCodesClimateOrder])
                headers.append('WeightByBuilding')
                cityWeightRow = ['','','']
                for rep in ['perc','abs','bas','mod']:
                    cityWeightRow.extend(['','','',''])
                    cityWeightRow.extend(['' for c in cityCodesClimateOrder])
                cityWeightRow.append('WeightByCity')
                writer.writerow(headers)
                columnWeightedSumBasis = {c:0.0 for c in cityCodes}
                columnWeightedSumMod = {c:0.0 for c in cityCodes}
                columnWeightDenominator = {c:0.0 for c in cityCodes}
                grandTotalWeightSumBasis = 0.0
                grandTotalWeightSumMod = 0.0
                grandTotalWeightDenominator = 0.0
                totalWithSavingWeightSumBasis = 0.0
                totalWithSavingWeightSumMod = 0.0
                totalWithSavingWeightDenominator = 0.0
                for bldgCode in bldgCodes:
                    rowout = ['','',bldgCode,]
                    rowSum = 0.0
                    absDiffRowOut = [bldgCode,]
                    basisRowOut = [bldgCode,]
                    modRowOut = [bldgCode,]
                    rowCount = 0
                    rowWeightSumBasis = 0.0
                    rowWeightSumMod = 0.0
                    rowWeightDenominator = 0.0
                    for cityCode in cityCodesClimateOrder:
                        curOptColCityBldg = (meas,outVar,cityCode,bldgCode)
                        if curOptColCityBldg in rawResultDict:
                            [basisStr, modStr] = rawResultDict[curOptColCityBldg]
                        else:
                            basisStr = ''
                            modStr = ''
                        if is_number(basisStr) and is_number(modStr):
                            basisVal = float(basisStr)
                            modVal = float(modStr)
                            if basisVal != 0.0:
                                percChange = 100 * (modVal - basisVal) / basisVal
                                rowout.append("{0:.2f}%".format(percChange))
                                rowSum = rowSum + percChange
                                rowCount = rowCount + 1
                                absDiffRowOut.append(modVal - basisVal)
                                basisRowOut.append(basisVal)
                                modRowOut.append(modVal)
                                curWeight = getWeighting(bldgCode,cityCode)
                                rowWeightSumBasis = rowWeightSumBasis + basisVal * curWeight
                                rowWeightSumMod = rowWeightSumMod + modVal * curWeight
                                rowWeightDenominator = rowWeightDenominator + curWeight
                                columnWeightedSumBasis[cityCode] = columnWeightedSumBasis[cityCode] + basisVal * curWeight
                                columnWeightedSumMod[cityCode] = columnWeightedSumMod[cityCode] + modVal * curWeight
                                columnWeightDenominator[cityCode] = columnWeightDenominator[cityCode] + curWeight
                                grandTotalWeightSumBasis =  grandTotalWeightSumBasis + basisVal * curWeight
                                grandTotalWeightSumMod =  grandTotalWeightSumMod + modVal * curWeight
                                grandTotalWeightDenominator = grandTotalWeightDenominator + curWeight
                                if percChange < 0:
                                    totalWithSavingWeightSumBasis = totalWithSavingWeightSumBasis + basisVal * curWeight
                                    totalWithSavingWeightSumMod = totalWithSavingWeightSumMod + modVal * curWeight
                                    totalWithSavingWeightDenominator = totalWithSavingWeightDenominator + curWeight
                            else:
                                rowout.append('')
                                absDiffRowOut.append('')
                                basisRowOut.append('')
                                modRowOut.append('')
                        else:
                            rowout.append('')
                            absDiffRowOut.append('')
                            basisRowOut.append('')
                            modRowOut.append('')
                    weightedPercStr = ''
                    rowSimpAvgStr = ''
                    if rowCount > 0:
                        rowSimpAvg = rowSum / rowCount
                        rowSimpAvgStr = "{0:.2f}%".format(rowSimpAvg)
                        if rowWeightDenominator !=0:
                            weightedSumBasis = rowWeightSumBasis/rowWeightDenominator
                            weightedSumMod = rowWeightSumMod/rowWeightDenominator
                            if weightedSumBasis != 0.0:
                                weightedPerc = 100.0 * (weightedSumMod - weightedSumBasis)/weightedSumBasis
                                weightedPercStr = "{0:.2f}%".format(weightedPerc)
                    fullrow = rowout + [rowSimpAvgStr,] + ['','',''] + absDiffRowOut + ['','',''] + basisRowOut + ['','',''] + modRowOut + ['',] + rowout + [weightedPercStr,]
                    writer.writerow(fullrow)
                #blankrow = ['',]
                #writer.writerow(blankrow)
                for cityCode in cityCodesClimateOrder:
                    if columnWeightDenominator[cityCode] > 0.0:
                        weightedSumBasis = columnWeightedSumBasis[cityCode]/columnWeightDenominator[cityCode]
                        weightedSumMod = columnWeightedSumMod[cityCode]/columnWeightDenominator[cityCode]
                        if weightedSumBasis != 0.0:
                            weightedPerc = 100.0 * (weightedSumMod - weightedSumBasis)/weightedSumBasis
                            cityWeightRow.append("{0:.2f}%".format(weightedPerc))
                        else:
                            cityWeightRow.append('')
                    else:
                        cityWeightRow.append('')
                if grandTotalWeightDenominator > 0.0:
                    weightedSumBasis = grandTotalWeightSumBasis/grandTotalWeightDenominator
                    weightedSumMod = grandTotalWeightSumMod/grandTotalWeightDenominator
                    if weightedSumBasis != 0.0:
                        weightedPerc = 100.0 * (weightedSumMod - weightedSumBasis)/weightedSumBasis
                        cityWeightRow.append("{0:.2f}%".format(weightedPerc))
                    else:
                        cityWeightRow.append('')
                cityWeightRow.extend(['','totalWithSavings'])
                if totalWithSavingWeightDenominator > 0.0:
                    weightedSumBasis = totalWithSavingWeightSumBasis/totalWithSavingWeightDenominator
                    weightedSumMod = totalWithSavingWeightSumMod/totalWithSavingWeightDenominator
                    if weightedSumBasis != 0.0:
                        weightedPerc = 100.0 * (weightedSumMod - weightedSumBasis)/weightedSumBasis
                        cityWeightRow.append("{0:.2f}%".format(weightedPerc))
                    else:
                        cityWeightRow.append('')
                writer.writerow(cityWeightRow)

def createSelectedFenestrationTable():
    curBldg = ''
    curCity = ''
    selS = ''
    selEW = ''
    selN = ''
    siteS = ''
    siteEW = ''
    siteN = ''
    sourceS = ''
    sourceEW = ''
    sourceN = ''
    baseMeas = ''
    baseSite = ''
    baseSource = ''
    feneFound = False
    record = {}
    with open('0resultTablesFenestrationSelection.csv', 'wb') as fout:
        writer = csv.writer(fout)
        headerRow = ['Building', 'City', 'selS', 'selEW', 'selN',
          'baseMeas', 'baseTotalSiteEnergyPerCondArea', 'S-TotalSiteEnergyPerCondArea', 'EW-TotalSiteEnergyPerCondArea', 'N-TotalSiteEnergyPerCondArea',
          'baseTotalSourceEnergyPerCondArea', 'S-TotalSourceEnergyPerCondArea', 'EW-TotalSourceEnergyPerCondArea', 'N-TotalSourceEnergyPerCondArea',
          'percSiteBaseToMin','percSiteBaseToS','percSiteSToEW','percSiteEWToN',
          'percSourceBaseToMin','percSourceBaseToS','percSourceSToEW','percSourceEWToN',]
        writer.writerow(headerRow)
        with open('0resultTablesSelectedMeasures.csv', 'rb') as fin:
            reader = csv.reader(fin)
            for row in reader:
                #print row
                if len(row)>1:
                    if row[0]:
                        if curBldg:
                            fullRow = [curBldg, curCity, selS, selEW, selN, baseMeas, baseSite, siteS, siteEW, siteN, baseSource, sourceS, sourceEW, sourceN]
                            # compute percentage changes for site
                            baseSiteval = floatOr0(baseSite)
                            siteSval = floatOr0(siteS)
                            siteEWval = floatOr0(siteEW)
                            siteNval = floatOr0(siteN)
                            siteMin = minNon0([siteSval,siteEWval,siteNval])
                            percSiteBaseToMin = dividePercOrDash(baseSiteval,siteMin)
                            percSiteBaseToS = dividePercOrDash(baseSiteval,siteSval)
                            percSiteSToEW = dividePercOrDash(siteSval,siteEWval)
                            percSiteEWToN = dividePercOrDash(siteEWval,siteNval)
                            fullRow.extend([percSiteBaseToMin,percSiteBaseToS,percSiteSToEW,percSiteEWToN,])
                            # compute percentage changes for source
                            baseSourceval = floatOr0(baseSource)
                            sourceSval = floatOr0(sourceS)
                            sourceEWval = floatOr0(sourceEW)
                            sourceNval = floatOr0(sourceN)
                            sourceMin = minNon0([sourceSval,sourceEWval,sourceNval])
                            percSourceBaseToMin = dividePercOrDash(baseSourceval,sourceMin)
                            percSourceBaseToS = dividePercOrDash(baseSourceval,sourceSval)
                            percSourceSToEW = dividePercOrDash(sourceSval,sourceEWval)
                            percSourceEWToN = dividePercOrDash(sourceEWval,sourceNval)
                            fullRow.extend([percSourceBaseToMin,percSourceBaseToS,percSourceSToEW,percSourceEWToN,])
                            writer.writerow(fullRow)
                            record[(curBldg,curCity)] = fullRow
                            selS = ''
                            selEW = ''
                            selN = ''
                            siteS = ''
                            siteEW = ''
                            siteN = ''
                            sourceS = ''
                            sourceEW = ''
                            sourceN = ''
                            baseMeas = ''
                            baseSite = ''
                            baseSource =''
                            feneFound = False
                        curBldg = row[0]
                    if row[1]:
                        curCity = row[1]
                if len(row)>4:
                    if row[2] == 'EF01_FeneS':
                        selS = row[3]
                        siteS = row[4]
                        sourceS = row[6]
                        feneFound = True
                    elif row[2] == 'EF01_FeneEW':
                        selEW = row[3]
                        siteEW = row[4]
                        sourceEW = row[6]
                        feneFound = True
                    elif row[2] == 'EF01_FeneN':
                        selN = row[3]
                        siteN = row[4]
                        sourceN = row[6]
                        feneFound = True
                    elif not feneFound:
                        baseMeas = row[2] + row[3]
                        baseSite = row[4]
                        baseSource = row[6]

        # redo the computations on the last record. This seems messy to violate DRY but is simple
        fullRow = [curBldg, curCity, selS, selEW, selN, baseMeas, baseSite, siteS, siteEW, siteN, baseSource, sourceS, sourceEW, sourceN]
        # compute percentage changes for site
        baseSiteval = floatOr0(baseSite)
        siteSval = floatOr0(siteS)
        siteEWval = floatOr0(siteEW)
        siteNval = floatOr0(siteN)
        siteMin = minNon0([siteSval,siteEWval,siteNval])
        percSiteBaseToMin = dividePercOrDash(baseSiteval,siteMin)
        percSiteBaseToS = dividePercOrDash(baseSiteval,siteSval)
        percSiteSToEW = dividePercOrDash(siteSval,siteEWval)
        percSiteEWToN = dividePercOrDash(siteEWval,siteNval)
        fullRow.extend([percSiteBaseToMin,percSiteBaseToS,percSiteSToEW,percSiteEWToN,])
        # compute percentage changes for source
        baseSourceval = floatOr0(baseSource)
        sourceSval = floatOr0(sourceS)
        sourceEWval = floatOr0(sourceEW)
        sourceNval = floatOr0(sourceN)
        sourceMin = minNon0([sourceSval,sourceEWval,sourceNval])
        percSourceBaseToMin = dividePercOrDash(baseSourceval,sourceMin)
        percSourceBaseToS = dividePercOrDash(baseSourceval,sourceSval)
        percSourceSToEW = dividePercOrDash(sourceSval,sourceEWval)
        percSourceEWToN = dividePercOrDash(sourceEWval,sourceNval)
        fullRow.extend([percSourceBaseToMin,percSourceBaseToS,percSourceSToEW,percSourceEWToN,])
        writer.writerow(fullRow)
        record[(curBldg,curCity)] = fullRow

        # now create the building city grids
        if record:
            for i, v in enumerate(headerRow):
                writer.writerow(['',])
                writer.writerow(['',])
                writer.writerow([v,])
                #header
                rowOut = ['','building',]
                rowOut.extend(cityCodes)
                writer.writerow(rowOut)
                for bldg in bldgCodes:
                    rowOut = ['',bldg]
                    for city in cityCodes:
                        if (bldg,city) in record:
                            curRecord = record[(bldg,city)]
                            rowOut.append(curRecord[i])
                        else:
                            rowOut.append('')
                    writer.writerow(rowOut)


def is_number(s):
    try:
        float(s)
        return True
    except ValueError:
        return False

def floatOr0(s):
    if is_number(s):
        curVal = float(s)
    else:
        curVal = 0.0
    return curVal

def dividePercOrDash(a,b):
    if a != 0.0 and b != 0.0:
        result = (a - b) / a
        return "{0:.2f}%".format(result * 100)
    else:
        return '-'

def minNon0(listOfVals):
    minval = 9.9e99
    for curVal in listOfVals:
        if curVal != 0.0:
            if curVal < minval:
                minval = curVal
    return minval



def main():
    createNationalWeightTable()
    createSavingsSelectedMeasures()
    createSavingsAllMeasures()
    listOfIds = makeListOfMeasureIDs()
    createMeasureChangeByCityBldg(listOfIds)
    createSelectedFenestrationTable()

if __name__ == '__main__':
    main()
