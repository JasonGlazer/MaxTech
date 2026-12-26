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
import csv
import math
import subprocess
import shutil
import time
import glob
from pprint import pprint
import cPickle
import xml.etree.cElementTree as ET
# from xml.sax.saxutils import escape
import socket
import epXML2CSV
import epErrIncProc
from copy import deepcopy

useQuickSim = False       # to simulate four week of year rather than all 52 (changes baseOrig)
doSimulations = True    # to actually run EnergyPlus for each created IDF file
deleteExtraFiles = True  # if run was successful removes Audit, bnd, csv, dxf, eso, mdd, mtd, mtr, rdd, rvaudit, shd, svg, meter.csv, Zsz.csv, Ssz.csv
scenario = 0             # can be numbered 0 to 5 with 0 being all measures and 1 to 5 removing some measures

iddfile = "Energy+V8_3_0.idd"
libpathdir = 'lib830/'

computerName = socket.gethostname()
if computerName == 'Glazer-ASUS':  # JG
    pathto = "c:/eppy046/"
    libpath = "i:/1651/" + libpathdir  # the location of the PNL idf files for EnergyPlus 8.0.0
    iddsrc = "d:/projects/ASHRAE MaxTech 1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
elif computerName == 'Henninger-ASUS': # RH
    pathto = "c:/eppy046/"
    libpath = "d:/jg/1651/" + libpathdir
    iddsrc = "d:/JG/1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
elif computerName == 'Goliath': # OJ
    pathto = "c:/eppy046/"
    libpath = "c:/1651/" + libpathdir
    iddsrc = "c:/1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
elif computerName == 'wasryan': # WR
    pathto = "c:/eppy046/"
    libpath = "c:/1651/" + libpathdir
    iddsrc = "c:/1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
elif computerName == 'qosmio':
    pathto = "c:/eppy046/"
    libpath = "c:/1651/" + libpathdir
    iddsrc = "c:/1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
elif computerName == 'RyansPC':
    pathto = "c:/eppy046/"
    libpath = "f:/1651/" + libpathdir
    iddsrc = "f:/1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
elif 'WIN-' in computerName:
    pathto = "c:/eppy046/"
    libpath = "c:/1651/" + libpathdir
    iddsrc = "c:/1651/idd/"
    idddest = "c:/eppy046/resources/iddfiles/"
else:
    print computerName
    exit()

#    iddsrc = "C:/Users/Jason/Documents/projects/ASHRAE MaxTech 1651/idd/"
#    iddsrc = "C:/Users/jglazer/Documents/projects/ASHRAE MaxTech 1651/idd/"
#    iddsrc = "w:/projects/ASHRAE MaxTech 1651/idd/"
#    idddest = "C:/Python27/Lib/site-packages/eppy/resources/iddfiles/"
#    pathto = "C:/Python27/Lib/site-packages/eppy/"
#    libpath = "c:/Users/Jason/Documents/1651/lib810/"
#    libpath = "C:/1651/lib810/"

sys.path.append(pathto)

import modeleditor
from modeleditor import IDF
import hvacbuilder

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

cityWthrCodes = {'Albuquerque':'USA_NM_Albuquerque.Intl.AP.723650_TMY3.epw',
            'Baltimore':'USA_MD_Baltimore-Washington.Intl.AP.724060_TMY3.epw',
            'Boise':'USA_ID_Boise.Air.Terminal.726810_TMY3.epw',
            'Burlington':'USA_VT_Burlington.Intl.AP.726170_TMY3.epw',
            'Chicago':'USA_IL_Chicago-OHare.Intl.AP.725300_TMY3.epw',
            'Duluth':'USA_MN_Duluth.Intl.AP.727450_TMY3.epw',
            'El_Paso':'USA_TX_El.Paso.Intl.AP.722700_TMY3.epw',
            'Fairbanks':'USA_AK_Fairbanks.Intl.AP.702610_TMY3.epw',
            'Helena':'USA_MT_Helena.Rgnl.AP.727720_TMY3.epw',
            'Houston':'USA_TX_Houston-Bush.Intercontinental.AP.722430_TMY3.epw',
            'Memphis':'USA_TN_Memphis.Intl.AP.723340_TMY3.epw',
            'Miami':'USA_FL_Miami.Intl.AP.722020_TMY3.epw',
            'Phoenix':'USA_AZ_Phoenix-Sky.Harbor.Intl.AP.722780_TMY3.epw',
            'Riyadh':'SAU_Riyadh.404380_IWEC.epw',
            'Salem':'USA_OR_Salem-McNary.Field.726940_TMY3.epw',
            'San_Francisco':'USA_CA_San.Francisco.Intl.AP.724940_TMY3.epw',
            'Vancouver':'CAN_BC_Vancouver.718920_CWEC.epw'}

# Ext Load	XL01	LED exterior lighting
# Int Load	IE03	Highest Efficiency Office Equipment
# Int Load	IL06	High Performance Lighting (LED)
# Int Load	IL05	Shift from general to task illumination
# Int Load	DA02	Optimal Daylighting Control
# Int Load	DA05	Daylighting and Occupant Control by Fixture
# Envelope	EO04	Optimal Roof Insulation Level
# Envelope	EF01	Optimal Choice of Vertical Fenestration Construction
# Envelope	DP01	External Light Shelves
# System	    HDE01	High Performance Fans
# System	    HDP05	High Performance Ducts to Reduce Static Pressure
# System	    HS39	Indirect Evaporative Cooling
# System	    HV17	Demand controlled ventilation/CO2 controls
# System	    HC11	Multiple-zone VAV System Ventilation Optimization Control
# System	    HDE12	Optimal water/air cooling coils
# System	OccuHDO03pant sensors for air handling equipment
# System	    HV09	Energy Recovery Ventilators
# Plant/Eqp	HCE16	High Efficiency and Variable Speed Packaged DX Cooling
# Plant/Eqp	HHE06	High Efficiency Heat Pumps
# Plant/Eqp	HS03	Ground Source Heat Pump
# Plant/Eqp	HCE15	High Efficiency and Variable Speed Chillers
# Plant/Eqp	HS52	Heat recovery from chillers - heat recovery chiller
# Plant/Eqp	HHE05	High Efficiency Boilers
# Plant/Eqp	IE01	High efficiency building transformers
# System	    HS59	Chilled/cooled beam
# System	    HV02	Dedicated Outside Air System with Heat Recovery
# System	    HS29	Underfloor air distribution
# System	    HV06	Hybrid/Mixed Mode Ventilation
# System	    HS18	Radiant Heating and Cooling and DOAS
# Plant/Eqp	HS57	Variable refrigerant flow air conditioning

# a list of all baseline simulations
baselineCodes =['orig',
                'FixDSOA',
                'AutoAll',
                'FixOPHCJntrVAV',
                'FixAptHiCycle',
                'PrivOffc',
                'RandOcc',
                'Trnsfrmr',
                ]

# override for testing
# baselineCodes =['orig',]
# baselineCodes =['orig','Trnsfrmr']
# baselineCodes =['orig','AutoAll']
# baselineCodes =['orig', 'FixDSOA','AutoAll']
# baselineCodes =['orig','RandOcc']

# a list of all measure and options codes
measOptCodes = [ ['XL01_ExtLtg' ,['',]],
                 ['IE03_OffcEqp' ,['',]],                            # remove for scenario 3
                 ['IL06_IntLtg' ,['',]],                             # remove for scenario 2
                 ['IL05_TskIllm' ,['',]],                            # remove for scenario 2
                 ['DA02_DayLite',['']],                              # remove for scenario 1
                 ['EO04_RfInsul' ,['020','030','040','050',]],       # remove for scenario 4
                 ['EF01_FeneS',['M','N','S','U','V']],               # remove for scenario 5
                 ['EF01_FeneEW',['M','N','S','U','V']],              # remove for scenario 5
                 ['EF01_FeneN',['M','N','S','U','V']],               # remove for scenario 5
                 ['DP01_LitShlf' ,['14','18',]],                     # remove for scenario 1
                 ['DA05_DyLtFix_ignorePre',['',]],                   # remove for scenario 1
                 ['DA05_DyLtFix',['',]],                             # remove for scenario 1
                 ['HDE01_Fans',['',]],
                 ['HDP05_DuctPrs',['',]],
                 ['VENT',['HV17_DCVIAQP1000','HV17_DCVIAQP2000','HC11_VAVopt',]],
                 ['HDE12_WtrAir',['12_55','12_52', '12_49', '15_55','15_52', '15_49', '18_55','18_52', '18_49',]],
                 ['HDO03_OccAHU',['',]],
                 ['Pretreat' ,['HV09_ERV','HS39_EvapCl']],
                 ['DXorHP',['HCE16_DXcool','HHE06_HtPump','HS03_GSHP']],
                 ['HCE15_Chlr',['',]],
                 ['HS52_HtRecCh',['06','12','18']],
                 ['HHE05_Boiler',['',]],
                 ['IE01_Trnsfrm' ,['',]],
                 ['MAJOR',['HS59_ChlBeam','HV02_DOASrec','HS29_UFAD','HV06_MixVent_18','HV06_MixVent_20','HS18_RadDOAS','HS57_VRF']],
                ]

# for specific scenarios remove certain measures - these need to be copied exactly from the list above
if scenario >= 1:
    measOptCodes.remove(['DA02_DayLite',['']])
    measOptCodes.remove(['DP01_LitShlf' ,['14','18',]])
    measOptCodes.remove(['DA05_DyLtFix_ignorePre',['',]])
    measOptCodes.remove(['DA05_DyLtFix',['',]])
if scenario >= 2:
    measOptCodes.remove(['IL06_IntLtg' ,['',]])
    measOptCodes.remove(['IL05_TskIllm' ,['',]])
if scenario >= 3:
    measOptCodes.remove(['IE03_OffcEqp' ,['',]])
if scenario >= 4:
    measOptCodes.remove(['EO04_RfInsul' ,['020','030','040','050',]])
if scenario >= 5:
    measOptCodes.remove(['EF01_FeneS',['M','N','S','U','V']])
    measOptCodes.remove(['EF01_FeneEW',['M','N','S','U','V']])
    measOptCodes.remove(['EF01_FeneN',['M','N','S','U','V']])
# pprint(measOptCodes)

# override the long list above with a single measure when testing baseline only
# measOptCodes = [ ['XL01_ExtLtg' ,['',]]]
# measOptCodes = [ ['DA02_DayLite' ,['',]]]
# measOptCodes = ['MAJOR',['HS18_RadDOAS',]],
# measOptCodes = ['MAJOR',['HV02_DOASrec',]],
# measOptCodes = ['MAJOR',['HS59_ChlBeam',]],
# measOptCodes = ['MAJOR',['HS57_VRF',]],
# measOptCodes = ['MAJOR',['HS29_UFAD',]],
# measOptCodes = ['MAJOR',['HV06_MixVent_18',]],
# measOptCodes = ['VENT',['HC11_VAVopt',]],
# measOptCodes = ['HDO03_OccAHU',['',]],
# measOptCodes = ['HS52_HtRecCh',['06',]],
# measOptCodes = ['HS52_HtRecCh',['06','08','10','12','14','16','18','20']],
# measOptCodes = ['DXorHP',['HHE06_HtPump',]],
# measOptCodes =  ['DXorHP',['HS03_GSHP',]],
# measOptCodes =  ['DXorHP',['HCE16_DXcool',]],
# measOptCodes =  ['DXorHP',['HCE16_DXcool','HHE06_HtPump','HS03_GSHP']],
# measOptCodes = ['Pretreat' ,['HS39_EvapCl']],
# measOptCodes = ['IL06_IntLtg' ,['',]],
# measOptCodes = ['IE01_Trnsfrm' ,['',]],
# measOptCodes = ['EF01_FeneEW',['M',]],
# measOptCodes =   [['IL06_IntLtg' ,['',]],]
# measOptCodes =   [['DP01_LitShlf' ,['14',]]]
# measOptCodes =   [['HHE05_Boiler',['',]],]
# measOptCodes =  [['HDO03_OccAHU',['',]],
#                  ['MAJOR',['HS18_RadDOAS',]],]
# measOptCodes =  [['HS52_HtRecCh',['06',]],
#                 ['MAJOR',['HV06_MixVent_18',]],]
# measOptCodes =  [['HS52_HtRecCh',['06',]],  #SecondarySchool elpaso 18 fails, 10 fails
#                 ['MAJOR',['HS29_UFAD',]],]
# measOptCodes = [
#               ['IE03_OffcEqp' ,['',]],
#               ['IL06_IntLtg' ,['',]],
#               ['IL05_TskIllm' ,['',]],
#               ['DA02_DayLite',['']],
#               ['EO04_RfInsul' ,['050',]],
#               ['EF01_FeneS',['V']],
#               ['EF01_FeneEW',['U',]],
#               ['EF01_FeneN',['U',]],
#               ['HDE01_Fans',['',]],
#               ['HDP05_DuctPrs',['',]],
#               ['VENT',['HV17_DCVIAQP2000',]],
#               ['HDE12_WtrAir',['12_49', ]],
#               ['Pretreat' ,['HV09_ERV',]],
#               ['HCE15_Chlr',['',]],
#               ['HHE05_Boiler',['',]],
#               ['MAJOR',['HV02_DOASrec',]],]
# measOptCodes =  [['HS52_HtRecCh',['06',]],
#                 ['MAJOR',['HV06_MixVent_18',]],]
# measOptCodes =  [['IE03_OffcEqp' ,['',]],
#                  ['IL06_IntLtg' ,['',]],
#                  ['EO04_RfInsul' ,['020',]],
#                  ['EF01_FeneS',['V',]],
#                  ['EF01_FeneEW',['M',]],]
# measOptCodes = [ #['IL06_IntLtg' ,['',]],
#                 #['DA02_DayLite',['']],
#                 #['EO04_RfInsul' ,['050',]],
#                 #['EF01_FeneS',['V']],
#                 #['EF01_FeneEW',['V']],
#                 #['DP01_LitShlf' ,['14',]],
#                 ['DA05_DyLtFix_ignorePre',['',]],
#                 ['DA05_DyLtFix',['',]],
#                 #['HDE01_Fans',['',]],
#                 ]
# measOptCodes = [ ['IE03_OffcEqp' ,['',]],
#                 ['IL06_IntLtg',['']],
#                 ['IE01_Trnsfrm' ,['',]],
#                 ['MAJOR',['HS18_RadDOAS',]],]
# measOptCodes = [ ['Pretreat' ,['HV09_ERV',]],
#                 ['MAJOR',['HV02_DOASrec',]],]
# measOptCodes = [ ['IL06_IntLtg' ,['',]],
#                 ['IL05_TskIllm' ,['',]],]
# measOptCodes = [
#               ['IE03_OffcEqp' ,['',]],
#               ['IL06_IntLtg' ,['',]],
#               ['EO04_RfInsul' ,['050',]],
#               ['EF01_FeneS',['M']],
#               ['EF01_FeneEW',['N',]],
#               ['EF01_FeneN',['M',]],
#               ['HDE01_Fans',['',]],
#               ['HDP05_DuctPrs',['',]],
#               ['VENT',['HV17_DCVIAQP2000',]],
#               ['HDE12_WtrAir',['15_49',]],
#               ['HDO03_OccAHU',['',]],
#               ['Pretreat' ,['HS39_EvapCl',]],
#               ['HCE15_Chlr',['',]],
#               ['HS52_HtRecCh',['18',]],
#               ['HHE05_Boiler',['',]],
#               ['MAJOR',['HV02_DOASrec',]],]
# measOptCodes = [ ['IE01_Trnsfrm' ,['',]],
#                 ['MAJOR',['HS18_RadDOAS','HS57_VRF']],]
# measOptCodes = [ ['IE03_OffcEqp' ,['',]],
#                 ['IL06_IntLtg' ,['',]],
#                 ['IL05_TskIllm' ,['',]],
#                 ['DA02_DayLite',['']],
#                 ['EO04_RfInsul' ,['050',]],
#                 ['EF01_FeneS',['U',]],
#                 ['EF01_FeneEW',['V',]],
#                 ['EF01_FeneN',['V',]],
#                 ['DP01_LitShlf' ,['14',]],]
# measOptCodes = [ ['IE03_OffcEqp' ,['',]],
#                 ['IL06_IntLtg' ,['',]],
#                 ['IL05_TskIllm' ,['',]],
#                 ['DA02_DayLite',['']],
#                 ['EO04_RfInsul' ,['050',]],
#                 ['EF01_FeneS',['S']],
#                 ['EF01_FeneEW',['M']],
#                 ['DP01_LitShlf' ,['18',]],
#                 ['HDE01_Fans',['',]],
#                 ['HDP05_DuctPrs',['',]],
#                 ['Pretreat' ,['HS39_EvapCl',]],
#                 ['DXorHP',['HCE16_DXcool',]],
#                 ['MAJOR',['HV02_DOASrec',]],
#                ]
# measOptCodes = [
#                 ['DXorHP',['HS03_GSHP',]],
#                 ['MAJOR',['HS59_ChlBeam',]],
#                ]
# measOptCodes = [
#                 ['HDE01_Fans',['',]],
#                 ['Pretreat' ,['HV09_ERV',]],
#                 ]
# measOptCodes =   [
#                 ['MAJOR',['HS59_ChlBeam','HV02_DOASrec','HS29_UFAD','HV06_MixVent_18','HV06_MixVent_20','HS18_RadDOAS','HS57_VRF']],
#                 ]
# measOptCodes =   [
#                 ['Pretreat' ,['HS39_EvapCl']],
#                 ['DXorHP',['HHE06_HtPump',]],
#                 ['MAJOR',['HS59_ChlBeam',]],
#                 ]
# measOptCodes =   [
#                 ['DP01_LitShlf' ,['18',]],
#                 ['MAJOR',['HS29_UFAD',]],
#                 ]
# measOptCodes =   [
#                 ['VENT',['HC11_VAVopt',]],
#                 ['Pretreat' ,['HS39_EvapCl',]],
#                 ]
# measOptCodes =   [
#                  ['Pretreat' ,['HS39_EvapCl',]],
#                  ['MAJOR' ,['HV02_DOASrec',]],
#                  ]
# measOptCodes = [
#               ['IE03_OffcEqp' ,['',]],
#               ['IL06_IntLtg' ,['',]],
#               ['IL05_TskIllm' ,['',]],
#               ['DA02_DayLite',['']],
#               ['EO04_RfInsul' ,['050',]],
#               ['EF01_FeneS',['M']],
#               ['EF01_FeneEW',['N',]],
#               ['EF01_FeneN',['M',]],
#               ['DA05_DyLtFix_ignorePre',['',]],
#               ['DA05_DyLtFix',['',]],
#               ['HDE01_Fans',['',]],
#               ['HDP05_DuctPrs',['',]],
#               ['VENT',['HV17_DCVIAQP2000',]],
#               ['HDE12_WtrAir',['15_52',]],
#               ['Pretreat' ,['HS39_EvapCl',]],
#               ['DXorHP',['HHE06_HtPump',]],
#               ]



## complete list
## measOptCodesComplete = [ ['XL01_ExtLtg' ,['',]],
##                 ['IE03_OffcEqp' ,['',]],
##                 ['IL06_IntLtg' ,['',]],
##                 ['IL05_TskIllm' ,['',]],
##                 ['DA02_DayLite',['']],
##                 ['EO04_RfInsul' ,['012','014','016','018',
##                           '020','022','024','026','028',
##                           '030','032','034','036','038',
##                           '040','042','044','046','048',
##                           '050',]],
##                 ['EF01_FeneS',['M','N','O','P','Q','R','S','T','U','V']],
##                 ['EF01_FeneW',['M','N','O','P','Q','R','S','T','U','V']],
##                 ['EF01_FeneE',['M','N','O','P','Q','R','S','T','U','V']],
##                 ['EF01_FeneN',['M','N','O','P','Q','R','S','T','U','V']],
##                 ['DP01_LitShlf' ,['12','14','16','18','20']],
##                 ['DA05_DyLtFix',['',]],
##                 ['HDE01_Fans',['',]],
##                 ['HDP05_DuctPrs',['',]],
##                 ['VENT',['HV17_DCVIAQP1000','HV17_DCVIAQP2000', 'HC11_VAVopt',]],
##                 ['HDE12_WtrAir',['10_55','10_53', '10_51', '10_49',
##                                  '12_55','12_53', '12_51', '12_49',
##                                  '14_55','14_53', '14_51', '14_49',
##                                  '16_55','16_53', '16_51', '16_49',
##                                  '18_55','18_53', '18_51', '18_49',]],
##                 ['HDO03_OccAHU',['',]],
##                 ['Pretreat' ,['HV09_ERV','HS39_EvapCl']],
##                 ['DXorHP',['HCE16_DXcool','HHE06_HtPump','HS03_GSHP']],
##                 ['HCE15_Chlr',['',]],
##                 ['HS52_HtRecCh',['02','03','04','05','06','08','10','12','14','16','18','20']],
##                 ['HHE05_Boiler',['',]],
##                 ['IE01_Trnsfrm' ,['',]],
##                 ['MAJOR',['HS59_ChlBeam','HV02_DOASrec','HS29_UFAD','HV06_MixVent_16','HV06_MixVent_18','HV06_MixVent_20','HS18_RadDOAS','HS57_VRF']],
##                ]


## these are combinations of building and measure that do not need to be run. See SimulationPlanning.xmlx spreadsheet for automaticaly creating this.
notApplicable = {
"RandOcc":["OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","SchoolSecondary","Warehouse","OfficeLarge",], # added the same as HDO03_OccAHU
"PrivOffc":['ApartmentHighRise','ApartmentMidRise','Hospital','HotelLarge','HotelSmall','OutPatientHealthCare','RestaurantFastFood','RestaurantSitDown','RetailStandalone','RetailStripmall','SchoolPrimary','SchoolSecondary','Warehouse'],
"FixOPHCJntrVAV":['ApartmentHighRise','ApartmentMidRise','Hospital','HotelLarge','HotelSmall','OfficeLarge','OfficeMedium','OfficeSmall','RestaurantFastFood','RestaurantSitDown','RetailStandalone','RetailStripmall','SchoolPrimary','SchoolSecondary','Warehouse'],
"FixAptHiCycle":['ApartmentMidRise','Hospital','HotelLarge','HotelSmall','OfficeLarge','OfficeMedium','OfficeSmall','OutPatientHealthCare','RestaurantFastFood','RestaurantSitDown','RetailStandalone','RetailStripmall','SchoolPrimary','SchoolSecondary','Warehouse'],
"IL05_TskIllm":["Hospital","HotelLarge","OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall",],
"DP01_LitShlf":["Warehouse",],
"HC11_VAVopt":["ApartmentHighRise","ApartmentMidRise","HotelSmall","OfficeSmall","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","Warehouse",],
"HDE12_WtrAir":["ApartmentHighRise","ApartmentMidRise","HotelSmall","OfficeMedium","OfficeSmall","OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","Warehouse",],
"HDO03_OccAHU":["OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","SchoolSecondary","Warehouse","OfficeLarge",],
"HCE16_DXcool":["ApartmentHighRise","Hospital","HotelLarge","OfficeLarge",],
"HHE06_HtPump":["Hospital","HotelLarge","OfficeMedium","OutPatientHealthCare",], # used to include "OfficeLarge",
"HS03_GSHP":["Hospital","HotelLarge","HotelSmall","OfficeLarge","OfficeMedium","OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","SchoolSecondary",],
"HCE15_Chlr":["ApartmentHighRise","ApartmentMidRise","HotelSmall","OfficeMedium","OfficeSmall","OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","Warehouse",],
"HS52_HtRecCh":["ApartmentHighRise","ApartmentMidRise","HotelSmall","OfficeMedium","OfficeSmall","OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","SchoolPrimary","Warehouse",],
"HHE05_Boiler":["ApartmentMidRise","HotelSmall","OfficeMedium","OfficeSmall","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","Warehouse",],
"HS29_UFAD":["ApartmentHighRise","ApartmentMidRise","Hospital","HotelLarge","HotelSmall","OfficeSmall","OutPatientHealthCare","RestaurantFastFood","RestaurantSitDown","RetailStandalone","RetailStripmall","Warehouse",],
}

# (bldgCode,cityCode,measureCode,optionCode)
combinationNotApplicable = [
# HDE12_WtrAir to fix " ** Severe  ** Calculation of cooling coil design UA failed for coil" (sometimes shows up in later measures)
('Hospital','Albuquerque','HDE12_WtrAir','15_55'),
('Hospital','Albuquerque','HDE12_WtrAir','15_52'),
('Hospital','Albuquerque','HDE12_WtrAir','15_49'),
('Hospital','Albuquerque','HDE12_WtrAir','18_55'),
('Hospital','Albuquerque','HDE12_WtrAir','18_52'),
('Hospital','Albuquerque','HDE12_WtrAir','18_49'),
('Hospital','Boise','HDE12_WtrAir','18_55'),
('Hospital','Boise','HDE12_WtrAir','18_52'),
('Hospital','Boise','HDE12_WtrAir','18_49'),
('Hospital','El_Paso','HDE12_WtrAir','15_55'),
('Hospital','El_Paso','HDE12_WtrAir','15_52'),
('Hospital','El_Paso','HDE12_WtrAir','15_49'),
('Hospital','El_Paso','HDE12_WtrAir','18_55'),
('Hospital','El_Paso','HDE12_WtrAir','18_52'),
('Hospital','El_Paso','HDE12_WtrAir','18_49'),
('Hospital','Helena','HDE12_WtrAir','15_55'),
('Hospital','Helena','HDE12_WtrAir','15_52'),
('Hospital','Helena','HDE12_WtrAir','15_49'),
('Hospital','Helena','HDE12_WtrAir','18_55'),
('Hospital','Helena','HDE12_WtrAir','18_52'),
('Hospital','Helena','HDE12_WtrAir','18_49'),
('HotelLarge','Albuquerque','HDE12_WtrAir','18_55'),
('HotelLarge','Albuquerque','HDE12_WtrAir','18_52'),
('HotelLarge','Albuquerque','HDE12_WtrAir','18_49'),
('HotelLarge','Helena','HDE12_WtrAir','18_55'),
('HotelLarge','Helena','HDE12_WtrAir','18_52'),
('HotelLarge','Helena','HDE12_WtrAir','18_49'),
('OfficeLarge','Albuquerque','HDE12_WtrAir','15_55'),
('OfficeLarge','Albuquerque','HDE12_WtrAir','15_52'),
('OfficeLarge','Albuquerque','HDE12_WtrAir','15_49'),
('OfficeLarge','Albuquerque','HDE12_WtrAir','18_55'),
('OfficeLarge','Albuquerque','HDE12_WtrAir','18_52'),
('OfficeLarge','Albuquerque','HDE12_WtrAir','18_49'),
('OfficeLarge','Helena','HDE12_WtrAir','18_55'),
('OfficeLarge','Helena','HDE12_WtrAir','18_52'),
('OfficeLarge','Helena','HDE12_WtrAir','18_49'),
('SchoolSecondary','Albuquerque','HDE12_WtrAir','15_55'),
('SchoolSecondary','Albuquerque','HDE12_WtrAir','15_52'),
('SchoolSecondary','Albuquerque','HDE12_WtrAir','15_49'),
('SchoolSecondary','Albuquerque','HDE12_WtrAir','18_55'),
('SchoolSecondary','Albuquerque','HDE12_WtrAir','18_52'),
('SchoolSecondary','Albuquerque','HDE12_WtrAir','18_49'),
('SchoolSecondary','Helena','HDE12_WtrAir','15_55'),
('SchoolSecondary','Helena','HDE12_WtrAir','15_52'),
('SchoolSecondary','Helena','HDE12_WtrAir','15_49'),
('SchoolSecondary','Helena','HDE12_WtrAir','18_55'),
('SchoolSecondary','Helena','HDE12_WtrAir','18_52'),
('SchoolSecondary','Helena','HDE12_WtrAir','18_49'),
('SchoolSecondary','El_Paso','HDE12_WtrAir','15_55'),
('SchoolSecondary','El_Paso','HDE12_WtrAir','15_52'),
('SchoolSecondary','El_Paso','HDE12_WtrAir','15_49'),
('SchoolSecondary','El_Paso','HDE12_WtrAir','18_55'),
('SchoolSecondary','El_Paso','HDE12_WtrAir','18_52'),
('SchoolSecondary','El_Paso','HDE12_WtrAir','18_49'),
# major city/building/measure combinations that cause overheading errors
('Hospital','Albuquerque','MAJOR','HS18_RadDOAS'),
('Hospital','Fairbanks','MAJOR','HV06_MixVent_18'),
('OfficeLarge','Baltimore','MAJOR','HS29_UFAD'),
('OfficeLarge','El_Paso','MAJOR','HS29_UFAD'),
]

# print combinationNotApplicable

completedSimulations = []

zoneToSchMap = {}  # in the form zone name: scheduleName  such as  'Perimeter_top_ZN_1': 'BLDG_LIGHT_SCH' used by DA05

# used by DA05
specialIllumSetpt = {'Hospital|LOBBY_RECORDS_FLR_1':	375,
                     'HotelLarge|CAFE_FLR_1':	375,
                     'HotelLarge|LOBBY_FLR_1':	375,
                     'HotelLarge|BANQUET_FLR_6':	375,
                     'HotelLarge|DINING_FLR_6':	375,
                     'HotelSmall|FRONTLOUNGEFLR1':	375,
                     'OutPatientHealthCare|FLOOR 2 RECEPTION':	375,
                     'RestaurantFastFood|DINING':	375,
                     'RestaurantSitDown|DINING':	375,
                     'RetailStandalone|CORE_RETAIL':	550,
                     'SchoolPrimary|LOBBY_ZN_1_FLR_1':	375,
                     'SchoolPrimary|CAFETERIA_ZN_1_FLR_1':	375,
                     'SchoolSecondary|LOBBY_ZN_1_FLR_1':	375,
                     'SchoolSecondary|LOBBY_ZN_1_FLR_2':	375,
                     'SchoolSecondary|AUDITORIUM_ZN_1_FLR_1':	375,
                     'SchoolSecondary|LIBRARY_MEDIA_CENTER_ZN_1_FLR_2':	375,
                     'SchoolSecondary|CAFETERIA_ZN_1_FLR_1':	375,
                     'Warehouse|ZONE2 FINE STORAGE':	300,
                     'Warehouse|ZONE3 BULK STORAGE':	200}

# used by HDO03
occuCntlZoneWords = {
                 'ApartmentHighRise':'Apartment',
                 'ApartmentMidRise':'Apartment',  # Zone name not People name
                 'Hospital':'PatRoom',
                 'HotelLarge':'Room',
                 'HotelSmall':'GuestRoom',
                 'OfficeLarge':'Perimeter',
                 'OfficeMedium':'Perimeter',
                 'OfficeSmall':'Perimeter',
                 'OutPatientHealthCare':'qqqq', # should not be found
                 'RestaurantFastFood':'qqqq',
                 'RestaurantSitDown':'qqqq',
                 'RetailStandalone':'qqqq',
                 'RetailStripmall':'qqqq',
                 'SchoolPrimary':'qqqq',
                 'SchoolSecondary':'qqqq',
                 'Warehouse':'qqqq' }


unoccupStPts = {   #  form:  bldg, [heating, cooling]
                 'ApartmentHighRise':[18.9,  27.2],  # no setback normally - normal schedule is 21.7 heating 24.4 cooling for all hours - use 2.8C setback/setup
                 'ApartmentMidRise': [18.9,  27.2],  # no setback normally - normal schedule is 21.7 heating 24.4 cooling for all hours - use 2.8C setback/setup
                 'Hospital':         [19,    26],    # no setback normally - normal schedule is 21 heating 24 cooling for all hours - use 2C setback/setup
                 'HotelLarge':       [18.889,23.333],
                 'HotelSmall':       [18.889,23.333],
                 'OfficeLarge':      [15.6,  26.7],
                 'OfficeMedium':     [15.6,  26.7],
                 'OfficeSmall':      [15.56, 29.44]}

# used by HHE06
OrigCOPtoEquipClass = {3.299403351: "ExtmLrg760",
                           3.29940335082: "ExtmLrg760",
                           3.399288815: "VeryLrg240to760",
                           3.39928881549: "VeryLrg240to760",
                           3.73: "PTAC",
                           3.81: "PTAC", #90.1-2013
                           3.732240364: "Lrg135to240",
                           3.73224036438: "Lrg135to240",
                           3.798830674: "Med65to135",
                           3.79883067416: "Med65to135",
                           3.911568069: "Sml65",
                           3.91156806861: "Sml65",
                           4.1171323549: "Sml65",  #90.1-2013
                           # added if done after DX measure
                           4.89: "PTAC",
                           5.03: "Sml65",
                           4.97: "Med65to135",
                           4.89: "Lrg135to240",
                           4.47: "VeryLrg240to760",
                           4.34: "ExtmLrg760",
                           }

classTypeToCoolCOP = {
                       "PTAC":4.89,
                       "Sml65":5.03,
                       "Med65to135":4.97,
                       "Lrg135to240":4.89,
                       "VeryLrg240to760":4.47,
                       "ExtmLrg760":4.34,
                        }

classTypeToHeatCOP = {
                       "PTAC":5.539,
                       "Sml65":5.693,
                       "Med65to135":5.706,
                       "Lrg135to240":5.539,
                       "VeryLrg240to760":5.539,
                       "ExtmLrg760":5.539,
                        }

# used by HV02
zoneToHVACopSchName = {}

# ==================================================== BEGINNING OF MEASURES =========================

def createSpecificMeasure(oldFileName, newFileName, bldgCode, cityCode, measureCode, optionCode):
    print "measureCode:  ",measureCode
    print "--oldFileName:",oldFileName
    print "--newFileName:",newFileName
    if measureCode == 'XL01_ExtLtg':
        measXL01_ExtLtg(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'IE03_OffcEqp':
        measIE03_OffcEqp(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'IL06_IntLtg':
        measIL06_IntLtg(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'IL05_TskIllm':
        measIL05_TskIllm(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'DA02_DayLite':
        measDA02_DayLite(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'EO04_RfInsul':
        measEO04_RfInsul(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'EF01_FeneS':
        measEF01_Fene(oldFileName, newFileName, bldgCode, cityCode, optionCode,'S')
    elif measureCode == 'EF01_FeneW':
        measEF01_Fene(oldFileName, newFileName, bldgCode, cityCode, optionCode,'W')
    elif measureCode == 'EF01_FeneE':
        measEF01_Fene(oldFileName, newFileName, bldgCode, cityCode, optionCode,'E')
    elif measureCode == 'EF01_FeneN':
        measEF01_Fene(oldFileName, newFileName, bldgCode, cityCode, optionCode,'N')
    elif measureCode == 'EF01_FeneEW':
        measEF01_Fene(oldFileName, newFileName, bldgCode, cityCode, optionCode,'EW')
    elif measureCode == 'DP01_LitShlf':
        measDP01_LitShlf(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'DA05_DyLtFix_ignorePre':
        measDA05_DyLtFix_ignorePre(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'DA05_DyLtFix':
        measDA05_DyLtFix(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HDE01_Fans':
        measHDE01_Fans(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HDP05_DuctPrs':
        measHDP05_DuctPrs(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'Pretreat':
        if optionCode == 'HS39_EvapCl':
            measHS39_EvapCl(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode == 'HV09_ERV':
            measHV09_ERV(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'VENT':
        if optionCode == 'HV17_DCVIAQP1000':
            measHV17_DCV(oldFileName, newFileName, bldgCode, cityCode, optionCode, 'IndoorAirQualityProcedure',1000)
        elif optionCode == 'HV17_DCVIAQP2000':
            measHV17_DCV(oldFileName, newFileName, bldgCode, cityCode, optionCode, 'IndoorAirQualityProcedure',2000)
        elif optionCode == 'HC11_VAVopt':
            measHC11_VAVopt(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HDE12_WtrAir':
        measHDE12_WtrAir(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HDO03_OccAHU':
        measHDO03_OccAHU(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'DXorHP':
        if optionCode =='HCE16_DXcool':
            measHCE16_DXcool(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode =='HHE06_HtPump':
            measHHE06_HtPump(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode == 'HS03_GSHP':
            measHS03_GSHP(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HCE15_Chlr':
        measHCE15_Chlr(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HS52_HtRecCh':
        measHS52_HtRecCh(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'HHE05_Boiler':
        measHHE05_Boiler(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'IE01_Trnsfrm':
        measIE01_Trnsfrm(oldFileName, newFileName, bldgCode, cityCode, optionCode)
    elif measureCode == 'MAJOR':
        if optionCode == 'HS59_ChlBeam':
            measHS59_ChlBeam(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode == 'HV02_DOASrec':
            measHV02_DOASrec(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode == 'HS29_UFAD':
            measHS29_UFAD(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode == 'HV06_MixVent_16':
            measHV06_MixVent(oldFileName, newFileName, bldgCode, cityCode, optionCode, 16)
        elif optionCode == 'HV06_MixVent_18':
            measHV06_MixVent(oldFileName, newFileName, bldgCode, cityCode, optionCode, 18)
        elif optionCode == 'HV06_MixVent_20':
            measHV06_MixVent(oldFileName, newFileName, bldgCode, cityCode, optionCode, 20)
        elif optionCode == 'HS18_RadDOAS':
            measHS18_RadDOAS(oldFileName, newFileName, bldgCode, cityCode, optionCode)
        elif optionCode == 'HS57_VRF':
            measHS57_VRF(oldFileName, newFileName, bldgCode, cityCode, optionCode)

def appendMeasureToBuildingName(idfVar,measureCode,optionCode):
    bldgs = idfVar.idfobjects['BUILDING']
    # get rid of long discription after option code
    optionCodePieces = optionCode.split('_')
    option = optionCodePieces[0]
    for bldg in bldgs:
        origName = bldg.Name
        origNamePieces = origName.split('>')
        measHist = origNamePieces[1:]
        if option:
            measHist.append('{}-{}'.format(measureCode,option))
        else:
            measHist.append(measureCode)
        longName = origName
        while True:
            measHistString = '>'.join(measHist)
            longName = origNamePieces[0] + '>' + measHistString
            if len(longName) < 95:
                break
            else:
                measHist.pop(0)
        bldg.Name = longName

def getOrigBuildingName(idfVar):
    bldg = idfVar.idfobjects['BUILDING'][0]
    buildingLongName = bldg.Name
    origNamePieces = buildingLongName.split('>')
    origBuildingName = origNamePieces[0]
    return origBuildingName

def measXL01_ExtLtg(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'XL01',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    extLts = theIdf.idfobjects['EXTERIOR:LIGHTS']
    multiplier = 0.2210 #from measure spreadsheet
    for extLt in extLts:
        baselineLevel = float(extLt.Design_Level)
        measureLevel = baselineLevel * multiplier
        extLt.Design_Level = str(measureLevel)
    theIdf.saveas(newFileName)

def measIE03_OffcEqp(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'IE03',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    # the following are the Schedule Adjusted Overall Power Reduction W/m2 from IE03-analysis.xlsx
    measure   = {"ApartmentHighRise":1.0202,
                 "ApartmentMidRise":1.0202,
                 "Hospital":3.1552,
                 "HotelLarge":0.6062,
                 "HotelSmall":0.6212,
                 "OfficeLarge":4.3375,
                 "OfficeMedium":4.2931,
                 "OfficeSmall":3.7994,
                 "OutPatientHealthCare":2.8825,
                 "RestaurantFastFood":4.7327,
                 "RestaurantSitDown":4.7311,
                 "RetailStandalone":0.6903,
                 "RetailStripmall":0.6892,
                 "SchoolPrimary":3.5038,
                 "SchoolSecondary":3.5122,
                 "Warehouse":0.3435}
    keyAvoid =    [ "corridor",
                    "basement",
                    "laundry",
                    "mech",
                    "storage",
                    "kitchen",
                    "stair",
                    "plenum",
                    "gym",
                    "auditorium",
                    "Electrical",
                    "Elevator",
                    "Hall",
                    "Toilet",
                    "Utility",
                    "Janitor",
                    "attic",
                    "bathroom",
                    "restroom"
                  ]
    # since the area of a zone does not seem to be working use the area of the floor instead
    zoneFloorArea = {}
    bldgSurfDets = theIdf.idfobjects["BuildingSurface:Detailed".upper()]
    for bldgSurfDet in bldgSurfDets:
        if bldgSurfDet.Surface_Type == "Floor":
            zoneFloorArea[bldgSurfDet.Zone_Name] = bldgSurfDet.area
    elecEqps = theIdf.idfobjects['ElectricEquipment'.upper()]
    for elecEqp in elecEqps:
        if not containKeyword(elecEqp.Zone_or_ZoneList_Name,keyAvoid):
            if elecEqp.Design_Level_Calculation_Method == 'EquipmentLevel':
                area = zoneFloorArea[elecEqp.Zone_or_ZoneList_Name]
                baseDesLev = float(elecEqp.Design_Level)
                basePowerPerArea = baseDesLev/area
                measurePowerPerArea = basePowerPerArea - measure[bldgCode]
                measurePowerPerArea = max(measurePowerPerArea, 0)
                measureDesLev = measurePowerPerArea * area
                elecEqp.Design_Level = measureDesLev
            else:
                basePowerPerArea = elecEqp.Watts_per_Zone_Floor_Area
                measurePowerPerArea = basePowerPerArea - measure[bldgCode]
                measurePowerPerArea = max(measurePowerPerArea, 0)
                elecEqp.Watts_per_Zone_Floor_Area = measurePowerPerArea
    theIdf.saveas(newFileName)

def measIL06_IntLtg(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'IL06',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    mults = readMultipliersIL06()
    origBuildingName = getOrigBuildingName(theIdf)
    intLts = theIdf.idfobjects['LIGHTS']
    for intLt in intLts:
        baselineLevel = float(intLt.Watts_per_Zone_Floor_Area)
        curMult = getMultiplierIL06(origBuildingName,intLt.Zone_or_ZoneList_Name,mults)
        measureLevel = baselineLevel * curMult
        intLt.Watts_per_Zone_Floor_Area = measureLevel
    # some of the original buildings had transformers which included a small fraction of the lighting
    # which was presumed to be incandenscent and should go through the transfomer but the measure
    # assumes all lighting is LED and it should no longer be a load on the transformer. The easiest way
    # change this and not impact other routines is to change the EMS routine that computes this small
    # fraction.
    emsProgTrans = theIdf.getobject('EnergyManagementSystem:Program'.upper(),'Transformer_Load_Prog')
    if emsProgTrans: #not empty
        emsProgTrans.Program_Line_1 = 'SET Wired_LTG = 0.0'
    theIdf.saveas(newFileName)

def getMultiplierIL06(bldgName,zoneName,mults):
    for record in mults:
        if record[0] == bldgName:
            if record[2] == zoneName:
                return float(record[6])
    print "Multiplier not found: {} for {}".format(bldgName,zoneName)
    return 1.0 #make no change

def readMultipliersIL06():
    multipliers = []
    if os.path.exists('IL06-LED-IntLtg-Details-Measure.csv'):
        with open('IL06-LED-IntLtg-Details-Measure.csv', 'rb') as f:
            reader = csv.reader(f)
            for row in reader:
                multipliers.append(row)
    return multipliers

def measIL05_TskIllm(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'IL05',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    phrasesForOffice = ['Office',
                        'Records',
                        'Core',
                        'Perimeter',
                        'Dictation',
                        'Scheduling']
    phrasesToExclude = ['Elevator',
                        'Hall',
                        'Toilet',
                        'Retail']
    intLts = theIdf.idfobjects['lights'.upper()]
    lightSchdNames = []
    lightsToDupIndices = []
    # first scan through lights objects for ones that are offices, modify them and make a duplicate that is for the task
    for idx, intLt in enumerate(intLts):
        if containKeyword(intLt.Zone_or_ZoneList_Name,phrasesForOffice) and not containKeyword(intLt.Zone_or_ZoneList_Name,phrasesToExclude):
            lightsToDupIndices.append(idx) #gather list of indices so that not modifying a list while looping through it
            if intLt.Schedule_Name not in lightSchdNames:
                lightSchdNames.append(intLt.Schedule_Name)
    for idx in lightsToDupIndices:
        # theIdf.addidfobject(intLts[idx]) this was the syntax in the individual measure file. Not sure why it worked
        theIdf.copyidfobject(intLts[idx])
        intLts[-1].Name =  intLts[idx].Name + '_task'
        ## updated multipliers assume that 18% of total lighting is based on PG&E study:
        ##   Draft Measure Information Template ? Office Task Lighting Plug Load Circuit Control 2013 California Building Energy Efficiency Standards California Utilities Statewide Codes and Standards Team, March 2011
        ## the 0.9 is based on 10% reduction in illumination needed based on good design practice to optimize the task and ambient lighting. Higher numbers were justified in the original
        ## but they were not coupled with the already very high efficiency of the IL06 LED lighting measure.
        ## intLts[-1].Watts_per_Zone_Floor_Area =  intLts[idx].Watts_per_Zone_Floor_Area * 0.18 * 0.90   # was just 0.091 # see IL05-TaskIllum-Analysis.xlsx for task multiplier
        ## intLts[idx].Watts_per_Zone_Floor_Area = intLts[idx].Watts_per_Zone_Floor_Area * 0.82 * 0.90   # was just 0.409 # see IL05-TaskIllum-Analysis.xlsx for ambient multiplier
        # updated multipliers again. See MeasureEstimateREV in IL05-TaskIllum-Analysis.xlsx spreadsheet
        intLts[-1].Watts_per_Zone_Floor_Area =  0.390
        intLts[idx].Watts_per_Zone_Floor_Area = intLts[idx].Watts_per_Zone_Floor_Area * 0.50
        intLts[-1].EndUse_Subcategory = 'Task'
        if bldgCode != 'Warehouse':
            intLts[-1].Schedule_Name = intLts[idx].Schedule_Name + '_task'
        else:
            intLts[-1].Schedule_Name = 'SpecialWarehouseLighting_task'
    schdComps = theIdf.idfobjects['Schedule:Compact'.upper()]
    schdToDupIndices = []
    for idx,schdComp in enumerate(schdComps):
        if schdComp.Name in lightSchdNames:
            schdToDupIndices.append(idx) #gather list of indices so that not modifying a list while looping through it
    for idx in schdToDupIndices:
        # theIdf.addidfobject(schdComps[idx]) this was the syntax in the individual measure file. Not sure why it worked
        theIdf.copyidfobject(schdComps[idx])
        origSchd = schdComps[idx]
        newSchd = schdComps[-1]
        newSchd.Name = origSchd.Name + '_task'
        for fieldName in  newSchd.fieldnames:
            if newSchd[fieldName]:
                # print fieldName, newSchd[fieldName], is_number(newSchd[fieldName])
                if is_number(newSchd[fieldName]):
                    scheduleValue = float(newSchd[fieldName])
                    if scheduleValue>0.26:
                        newSchd[fieldName] = '0.26'
    if bldgCode == 'Warehouse':
        warehouseLiteTaskSchd = theIdf.newidfobject("Schedule:Compact".upper())
        warehouseLiteTaskSchd.Name = "SpecialWarehouseLighting_task"
        warehouseLiteTaskSchd.Schedule_Type_Limits_Name = "Any Number"
        warehouseLiteTaskSchd.Field_1 = "Through: 12/31"
        warehouseLiteTaskSchd.Field_2 = "For: Weekdays Saturday SummerDesignDay WinterDesignDay "
        warehouseLiteTaskSchd.Field_3 = "Until: 6:00"
        warehouseLiteTaskSchd.Field_4 = "0.18"
        warehouseLiteTaskSchd.Field_5 = "Until: 7:00"
        warehouseLiteTaskSchd.Field_6 = "0.23"
        warehouseLiteTaskSchd.Field_7 = "Until: 17:00"
        warehouseLiteTaskSchd.Field_8 = "0.26"
        warehouseLiteTaskSchd.Field_9 = "Until: 24:00"
        warehouseLiteTaskSchd.Field_10 = "0.18"
        warehouseLiteTaskSchd.Field_11 = "For: Sunday Holidays AllOtherDays"
        warehouseLiteTaskSchd.Field_12 = "Until: 24:00"
        warehouseLiteTaskSchd.Field_13 = "0.18"
    theIdf.saveas(newFileName)


def measDA02_DayLite(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'DA02','')
    adjustTransformerCapacity(theIdf,oldFileName)
# Step 1. For existing zones with daylighting control, change to continuous dimming
# plus off-step control. No change to other zones.
    dayLtCntrls = theIdf.idfobjects['Daylighting:Controls'.upper()]
    for dayLtCntrl in dayLtCntrls:
        dayLtCntrl.Lighting_Control_Type = 3
        dayLtCntrl.Minimum_Input_Power_Fraction_for_Continuous_Dimming_Control = 0.26
        dayLtCntrl.Minimum_Light_Output_Fraction_for_Continuous_Dimming_Control = 0.10
# Step 2. Same as Step 1 but move sensors for existing zones with daylighting control that
# do not have skylights to be centered if the same distance from the wall with windows and
# move the second sensor to 2/3 the distance into the secondary sidelit area.
    changeExistingDaylitZonesStep2(theIdf)
# Step 3. Same as Step 2 but add sensors for zones without skylights that did not have daylighting
# control originally assuming continuous dimming plus off-step control and sensor centered on the
# middle window using 2/3 of the distance for the primary sidelit area and 2/3 of the distance for
# the secondary sidelit area.
    # from the EO04 script deterimined that all files contain only BuildingSurface:Detailed
    bldgSurfDets = theIdf.idfobjects["BuildingSurface:Detailed".upper()]
    # from the EF01 script, deterimined that all files contain only FenestrationSurface:Detailed
    feneSurfs = theIdf.idfobjects['FenestrationSurface:Detailed'.upper()]
    zones = theIdf.idfobjects['Zone'.upper()]
    zoneNames = [zone.Name for zone in zones]
    dayLitZoneNames = [dayLtCntrl.Zone_Name  for dayLtCntrl in dayLtCntrls if dayLtCntrl.Zone_Name in zoneNames]
    for zone in zones:
        zoneArea = modeleditor.zonearea(theIdf, zone.Name)
        if not zone.Name in dayLitZoneNames:
            bldgSurfDetInZone = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name and sf.tilt == 90]
            bldgSurfDetInZoneNames = [sf.Name for sf in bldgSurfDetInZone]
            feneInZone = [fene for fene in feneSurfs if fene.Building_Surface_Name in bldgSurfDetInZoneNames and fene.tilt == 90]
            # print zone.Name,feneInZone,bldgSurfDetInZoneNames
            if len(feneInZone)>0:
                floorZs = [sf.Vertex_1_Z_coordinate for sf in bldgSurfDetInZone]
                floorZs.extend([sf.Vertex_3_Z_coordinate for sf in bldgSurfDetInZone])
                floorHt = min(floorZs)
                feneAzimuths = [fene.azimuth for fene in feneInZone]
                uniqFeneAzimuths = list(set(feneAzimuths))
                feneXs = [fene.Vertex_1_X_coordinate for fene in feneInZone]
                feneXs.extend([fene.Vertex_3_X_coordinate for fene in feneInZone])
                feneYs = [fene.Vertex_1_Y_coordinate for fene in feneInZone]
                feneYs.extend([fene.Vertex_3_Y_coordinate for fene in feneInZone])
                feneZs = [fene.Vertex_1_Z_coordinate for fene in feneInZone]
                feneZs.extend([fene.Vertex_3_Z_coordinate for fene in feneInZone])
                feneMinX = min(feneXs)
                feneMaxX = max(feneXs)
                feneMinY = min(feneYs)
                feneMaxY = max(feneYs)
                zoneXs = [sf.Vertex_1_X_coordinate for sf in bldgSurfDetInZone]
                zoneXs.extend([sf.Vertex_3_X_coordinate for sf in bldgSurfDetInZone])
                zoneXs.extend(feneXs)
                zoneYs = [sf.Vertex_1_Y_coordinate for sf in bldgSurfDetInZone]
                zoneYs.extend([sf.Vertex_3_Y_coordinate for sf in bldgSurfDetInZone])
                zoneYs.extend(feneYs)
                zoneMinX = min(zoneXs)
                zoneMaxX = max(zoneXs)
                zoneMinY = min(zoneYs)
                zoneMaxY = max(zoneYs)
                firstRefPtX = 0
                firstRefPtY = 0
                secondRefPtX = 0
                secondRefPtY = 0
                primSideLitWidthNS = sum([math.fabs(fene.Vertex_1_X_coordinate - fene.Vertex_3_X_coordinate) + 2 * 2 * 0.3048 for fene in feneInZone])
                primSideLitWidthEW = sum([math.fabs(fene.Vertex_1_Y_coordinate - fene.Vertex_3_Y_coordinate) + 2 * 2 * 0.3048 for fene in feneInZone])
                topOfGlazingHt = max(feneZs)
                headHt = topOfGlazingHt - floorHt
                # print zone.Name, topOfGlazingHt,floorHt, headHt
                if len(uniqFeneAzimuths) == 1 or len(uniqFeneAzimuths) == 2:
                    theIdf.newidfobject('Daylighting:Controls'.upper())
                    dayLtCntrls[-1].Zone_Name = zone.Name
                    dayLtCntrls[-1].Total_Daylighting_Reference_Points = 2
                    dayLtCntrls[-1].Illuminance_Setpoint_at_First_Reference_Point = 500
                    dayLtCntrls[-1].Illuminance_Setpoint_at_Second_Reference_Point = 500
                    dayLtCntrls[-1].Lighting_Control_Type = 3
                    dayLtCntrls[-1].Minimum_Input_Power_Fraction_for_Continuous_Dimming_Control = 0.26
                    dayLtCntrls[-1].Minimum_Light_Output_Fraction_for_Continuous_Dimming_Control = 0.10
                    dayLtCntrls[-1].Glare_Calculation_Azimuth_Angle_of_View_Direction_Clockwise_from_Zone_y_Axis = 0
                if len(uniqFeneAzimuths) == 1:  #all windows in one direction
                    sens1Dist = headHt * 0.67 #rule of thumb
                    sens2Dist = headHt * 1.67 #deeper into the zone following same rule of thumb for secondary daylit area
                    primSideLitWidth = primSideLitWidthNS + primSideLitWidthEW #only one of these variables should be non-zero
                    primSideLitArea = primSideLitWidth * headHt
                    primFrac = primSideLitArea/zoneArea
                    if primFrac>0.75:
                        primFrac = 0.75
                    secFrac = primFrac
                    if (primFrac + secFrac) > 1.0:
                        secFrac = 1.0 - primFrac
                    dayLtCntrls[-1].Fraction_of_Zone_Controlled_by_First_Reference_Point = primFrac
                    dayLtCntrls[-1].Fraction_of_Zone_Controlled_by_Second_Reference_Point = secFrac
                    dayLtCntrls[-1].Z_Coordinate_of_First_Reference_Point = floorHt + 0.762 # 2.5 feet above floor height
                    dayLtCntrls[-1].Z_Coordinate_of_Second_Reference_Point = floorHt + 0.762
                    if uniqFeneAzimuths[0] == 0:
                        firstRefPtX = (feneMinX + feneMaxX) / 2
                        firstRefPtY = max(feneMaxY - sens1Dist,feneMinY)
                        secondRefPtX = (feneMinX + feneMaxX) / 2
                        secondRefPtY = max(feneMaxY - sens2Dist,feneMinY)
                    elif uniqFeneAzimuths[0] == 90:
                        firstRefPtX = max(feneMaxX - sens1Dist,feneMinX)
                        firstRefPtY = (feneMinY + feneMaxY) / 2
                        secondRefPtX = max(feneMaxX - sens2Dist,feneMinX)
                        secondRefPtY = (feneMinY + feneMaxY) / 2
                    elif uniqFeneAzimuths[0] == 180:
                        firstRefPtX = (feneMinX + feneMaxX) / 2
                        firstRefPtY = min(feneMinY + sens1Dist,feneMaxY)
                        secondRefPtX = (feneMinX + feneMaxX) / 2
                        secondRefPtY = min(feneMinY + sens2Dist,feneMaxY)
                    elif uniqFeneAzimuths[0] == 270:
                        firstRefPtX = min(feneMinX + sens1Dist,feneMaxX)
                        firstRefPtY = (feneMinY + feneMaxY) / 2
                        secondRefPtX = min(feneMinX + sens2Dist,feneMaxX)
                        secondRefPtY = (feneMinY + feneMaxY) / 2
                elif len(uniqFeneAzimuths) == 2: #corner zone with windows in two directions
                    sensDist = headHt * 0.67 #rule of thumb
                    primSideLitAreaNS = primSideLitWidthNS * headHt
                    primSideLitAreaEW = primSideLitWidthEW * headHt
                    primFracNS = primSideLitAreaNS/zoneArea
                    primFracEW = primSideLitAreaEW/zoneArea
                    if (primFracNS + primFracEW) > 1.0:
                        primFracNS = 0.5
                        primFracEW = 0.5
                    dayLtCntrls[-1].Fraction_of_Zone_Controlled_by_First_Reference_Point = primFracNS
                    dayLtCntrls[-1].Fraction_of_Zone_Controlled_by_Second_Reference_Point = primFracEW
                    dayLtCntrls[-1].Z_Coordinate_of_First_Reference_Point = floorHt + 0.762 # 2.5 feet above floor height
                    dayLtCntrls[-1].Z_Coordinate_of_Second_Reference_Point = floorHt + 0.762
                    # first side of zone with glazing
                    if uniqFeneAzimuths[0] == 0:
                        firstRefPtX = (feneMinX + feneMaxX) / 2
                        firstRefPtY = max(feneMaxY - sensDist,feneMinY)
                    elif uniqFeneAzimuths[0] == 90:
                        firstRefPtX = max(feneMaxX - sensDist,feneMinX)
                        firstRefPtY = (feneMinY + feneMaxY) / 2
                    elif uniqFeneAzimuths[0] == 180:
                        firstRefPtX = (feneMinX + feneMaxX) / 2
                        firstRefPtY = min(feneMinY + sensDist,feneMaxY)
                    elif uniqFeneAzimuths[0] == 270:
                        firstRefPtX = min(feneMinX + sensDist,feneMaxX)
                        firstRefPtY = (feneMinY + feneMaxY) / 2
                    # second side of zone with glazing
                    if uniqFeneAzimuths[1] == 0:
                        secondRefPtX = (feneMinX + feneMaxX) / 2
                        secondRefPtY = max(feneMaxY - sensDist, feneMinY)
                    elif uniqFeneAzimuths[1] == 90:
                        secondRefPtX = max(feneMaxX - sensDist, feneMinX)
                        secondRefPtY = (feneMinY + feneMaxY) / 2
                    elif uniqFeneAzimuths[1] == 180:
                        secondRefPtX = (feneMinX + feneMaxX) / 2
                        secondRefPtY = min(feneMinY + sensDist, feneMaxY)
                    elif uniqFeneAzimuths[1] == 270:
                        secondRefPtX = min(feneMinX + sensDist, feneMaxX)
                        secondRefPtY = (feneMinY + feneMaxY) / 2
                if len(uniqFeneAzimuths) == 1 or len(uniqFeneAzimuths) == 2:
                    # check to make sure the points are within the boundary of the room and that they are no closer than 1/2 meter to the walls
                    # first define a box that is within the zone
                    insideBoxMinX = zoneMinX + 0.5
                    insideBoxMaxX = zoneMaxX - 0.5
                    insideBoxMinY = zoneMinY + 0.5
                    insideBoxMaxY = zoneMaxY - 0.5
                    dayLtCntrls[-1].X_Coordinate_of_First_Reference_Point =  max(min(firstRefPtX,insideBoxMaxX), insideBoxMinX)
                    dayLtCntrls[-1].Y_Coordinate_of_First_Reference_Point =  max(min(firstRefPtY,insideBoxMaxY), insideBoxMinY)
                    dayLtCntrls[-1].X_Coordinate_of_Second_Reference_Point = max(min(secondRefPtX,insideBoxMaxX), insideBoxMinX)
                    dayLtCntrls[-1].Y_Coordinate_of_Second_Reference_Point = max(min(secondRefPtY,insideBoxMaxY), insideBoxMinY)
    theIdf.saveas(newFileName)

def changeExistingDaylitZonesStep2(idfVar):
    building = idfVar.idfobjects['BUILDING'][0]
    # print >> f1, "------------------  Building Name:  %s --------------------" % (building.Name,)
    dayLtCntrls = idfVar.idfobjects['Daylighting:Controls'.upper()]
    # from the EO04 script deterimined that all files contain only BuildingSurface:Detailed
    bldgSurfDets = idfVar.idfobjects["BuildingSurface:Detailed".upper()]
    # from the EF01 script, deterimined that all files contain only FenestrationSurface:Detailed
    feneSurfs = idfVar.idfobjects['FenestrationSurface:Detailed'.upper()]
    zones = idfVar.idfobjects['Zone'.upper()]
    for zone in zones:
        for dayLtCntrl in dayLtCntrls:
            if zone.Name == dayLtCntrl.Zone_Name:
                hasSkylight = False
                feneAzimuths = set()
                for bldgSurfDet in bldgSurfDets:
                    if bldgSurfDet.Zone_Name == zone.Name:
                        for feneSurf in feneSurfs:
                            if feneSurf.Building_Surface_Name == bldgSurfDet.Name:
                                if feneSurf.tilt == 90:
                                    feneWidth = 0
                                    minDist1 = 99999999.9
                                    minDist2 = 99999999.9
                                    if is_number(dayLtCntrl.X_Coordinate_of_Second_Reference_Point):
                                        dayLtCntrlSecRefX = float(dayLtCntrl.X_Coordinate_of_Second_Reference_Point)
                                    else:
                                        dayLtCntrlSecRefX = 0.0
                                    if is_number(dayLtCntrl.Y_Coordinate_of_Second_Reference_Point):
                                        dayLtCntrlSecRefY = float(dayLtCntrl.Y_Coordinate_of_Second_Reference_Point)
                                    else:
                                        dayLtCntrlSecRefY = 0.0
                                    feneAzimuths.add(feneSurf.azimuth) # using sets so that each azimuth is only added once to the set
                                    if feneSurf.azimuth == 0: # north
                                        minDist1 = min(minDist1,bldgSurfDet.Vertex_1_Y_coordinate - dayLtCntrl.Y_Coordinate_of_First_Reference_Point)
                                        minDist2 = min(minDist2,bldgSurfDet.Vertex_1_Y_coordinate - dayLtCntrlSecRefY)
                                    elif feneSurf.azimuth == 180: # south
                                        minDist1 = min(minDist1,dayLtCntrl.Y_Coordinate_of_First_Reference_Point - bldgSurfDet.Vertex_1_Y_coordinate)
                                        minDist2 = min(minDist2,dayLtCntrlSecRefY - bldgSurfDet.Vertex_1_Y_coordinate)
                                    elif feneSurf.azimuth == 90: # east
                                        minDist1 = min(minDist1,bldgSurfDet.Vertex_1_X_coordinate - dayLtCntrl.X_Coordinate_of_First_Reference_Point)
                                        minDist2 = min(minDist2,bldgSurfDet.Vertex_1_X_coordinate - dayLtCntrlSecRefX)
                                    elif feneSurf.azimuth == 270: # west
                                        minDist1 = min(minDist1,dayLtCntrl.X_Coordinate_of_First_Reference_Point - bldgSurfDet.Vertex_1_X_coordinate)
                                        minDist2 = min(minDist2,dayLtCntrlSecRefX - bldgSurfDet.Vertex_1_X_coordinate)
                                else: # skylights
                                    hasSkylight = True
                if (not hasSkylight) and (minDist1 == minDist2) and (minDist1 > 0) and (minDist1 < 99999999.9) and (len(feneAzimuths) == 1):
                    onlyAzimuth = feneAzimuths.pop()
                    primToSecDist = minDist1 * 1.5 # the distance to the back of the primary sidelit area is 2/3 the distance to daylight sensor
                    avgX = (dayLtCntrl.X_Coordinate_of_First_Reference_Point + dayLtCntrl.X_Coordinate_of_Second_Reference_Point)/2
                    avgY = (dayLtCntrl.Y_Coordinate_of_First_Reference_Point + dayLtCntrl.Y_Coordinate_of_Second_Reference_Point)/2
                    if onlyAzimuth == 0:
                        dayLtCntrl.X_Coordinate_of_First_Reference_Point = avgX
                        dayLtCntrl.X_Coordinate_of_Second_Reference_Point = avgX
                        dayLtCntrl.Y_Coordinate_of_Second_Reference_Point = dayLtCntrl.Y_Coordinate_of_First_Reference_Point - primToSecDist
                    elif onlyAzimuth == 180:
                        dayLtCntrl.X_Coordinate_of_First_Reference_Point = avgX
                        dayLtCntrl.X_Coordinate_of_Second_Reference_Point = avgX
                        dayLtCntrl.Y_Coordinate_of_Second_Reference_Point = dayLtCntrl.Y_Coordinate_of_First_Reference_Point + primToSecDist
                    elif onlyAzimuth == 90:
                        dayLtCntrl.Y_Coordinate_of_First_Reference_Point = avgY
                        dayLtCntrl.Y_Coordinate_of_Second_Reference_Point = avgY
                        dayLtCntrl.X_Coordinate_of_Second_Reference_Point = dayLtCntrl.X_Coordinate_of_First_Reference_Point - primToSecDist
                    elif onlyAzimuth == 270:
                        dayLtCntrl.Y_Coordinate_of_First_Reference_Point = avgY
                        dayLtCntrl.Y_Coordinate_of_Second_Reference_Point = avgY
                        dayLtCntrl.X_Coordinate_of_Second_Reference_Point = dayLtCntrl.X_Coordinate_of_First_Reference_Point + primToSecDist
                    primFrac = dayLtCntrl.Fraction_of_Zone_Controlled_by_First_Reference_Point + dayLtCntrl.Fraction_of_Zone_Controlled_by_Second_Reference_Point
                    secFrac = primFrac
                    if (primFrac + secFrac) > 1.0:
                        secFrac = 1.0 - primFrac
                    dayLtCntrl.Fraction_of_Zone_Controlled_by_First_Reference_Point = primFrac
                    dayLtCntrl.Fraction_of_Zone_Controlled_by_Second_Reference_Point = secFrac
                    dayLtCntrl.Lighting_Control_Type = 3
                    dayLtCntrl.Minimum_Input_Power_Fraction_for_Continuous_Dimming_Control = 0.26
                    dayLtCntrl.Minimum_Light_Output_Fraction_for_Continuous_Dimming_Control = 0.10
                    dayLtCntrl.Glare_Calculation_Azimuth_Angle_of_View_Direction_Clockwise_from_Zone_y_Axis = 0

def measDA05_DyLtFix(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'DA05','')
    adjustTransformerCapacity(theIdf,oldFileName)
    # OfficeMedium-Chicago-0001-UTIL-DA05_DyLtFix_pre-liteSch.csv
    if useQuickSim:
        changeToQuickSim(theIdf)
    fileRoot,fileExt = os.path.splitext(newFileName)
    pieces = fileRoot.split('-')
    prevCount = int(pieces[2]) - 1 # go back to the previous simulation which should be DA05_DyLtFix_ignorePre
    schFileName = "{}-{}-{:04d}-DA05_DyLtFix_ignorePre-liteSch.csv".format(bldgCode, cityCode, prevCount)
    print "schFileName: ", schFileName
    if os.path.exists(schFileName):
        with open(schFileName) as f:
            firstLine = f.readline()
            firstLine = firstLine.rstrip('\r\n')
            print "firstLine:",firstLine
            zoneNamesInHeader = firstLine.split(',')
            print zoneNamesInHeader
        # remove daylighting
        dayLtCntrls = theIdf.idfobjects['Daylighting:Controls'.upper()]
        dayLtCntrls[:] = []
        # remove illuminance maps
        illumMaps = theIdf.idfobjects['Output:IlluminanceMap'.upper()]
        illumMaps[:] = []
        # create Schedule:Files
        schFiles = theIdf.idfobjects['Schedule:File'.upper()]
        for zne,sched in zoneToSchMap.items():
            if zne.upper() in zoneNamesInHeader:
                theIdf.newidfobject('Schedule:File'.upper())
                schFiles[-1].Name = zne + "_SchFile"
                schFiles[-1].File_Name = schFileName
                schFiles[-1].Column_Number = zoneNamesInHeader.index(zne.upper()) + 1 #add one because one based not zero based in EnergyPlus
                schFiles[-1].Rows_to_Skip_at_Top = 1
        # associate light schedules with schedule files
        lites = theIdf.idfobjects['Lights'.upper()]
        for lite in lites:
            if (lite.Zone_or_ZoneList_Name).upper() in zoneNamesInHeader:
                lite.Schedule_Name = lite.Zone_or_ZoneList_Name + "_SchFile"
    else:
        print "File does not exist for DA05", schFileName
    theIdf.saveas(newFileName)

def measEO04_RfInsul(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'EO04',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    multiplier = float(optionCode) / 10.0
    # deterimined that all files contain only BuildingSurface:Detailed
    bldgSurfDets = theIdf.idfobjects["BuildingSurface:Detailed".upper()]
    roofConsNames = []
    for bldgSurfDet in bldgSurfDets:
        if bldgSurfDet.Surface_Type == "Roof":
            if bldgSurfDet.Outside_Boundary_Condition == "Outdoors":
                if bldgSurfDet.Construction_Name not in roofConsNames:
                    roofConsNames.append(bldgSurfDet.Construction_Name)
    constructions = theIdf.idfobjects["construction".upper()]
    roofConstructions = [construction for construction in constructions if construction.Name in roofConsNames]
    matNames = matFromCons(roofConstructions)
    noMassMaterials = theIdf.idfobjects["Material:NoMass".upper()]
    roofNoMassMaterials = [material for material in noMassMaterials if material.Name in matNames]
    # if no material is found then it is most likely an attic
    if len(roofNoMassMaterials) == 0:
        atticZones=[]
        for bldgSurfDet in bldgSurfDets:
            if bldgSurfDet.Surface_Type == "Roof":
                if bldgSurfDet.Outside_Boundary_Condition == "Outdoors":
                    if bldgSurfDet.Zone_Name not in atticZones:
                        atticZones.append(bldgSurfDet.Zone_Name)
        atticFloorConNames=[]
        for bldgSurfDet in bldgSurfDets:
            if bldgSurfDet.Surface_Type == "Floor":
                if bldgSurfDet.Zone_Name in atticZones:
                    if bldgSurfDet.Construction_Name not in atticFloorConNames:
                        atticFloorConNames.append(bldgSurfDet.Construction_Name)
        atticFloorConstructions = [construction for construction in constructions if construction.Name in atticFloorConNames]
        atticFloorMatNames = matFromCons(atticFloorConstructions)
        atticFloorNoMassMaterials = [material for material in noMassMaterials if material.Name in atticFloorMatNames]
        roofNoMassMaterials = atticFloorNoMassMaterials
    # print "Building: {}".format(building.Name)
    # need to save the baseline levels before modifying them
    baselineLevels=[]
    for roofNoMassMaterial in roofNoMassMaterials:
        baselineLevels.append(float(roofNoMassMaterial.Thermal_Resistance))
    # now modify each generated IDF with multiplying the baseline levels
    for indx, roofNoMassMaterial in enumerate(roofNoMassMaterials):
        baselineLevel = baselineLevels[indx]
        measureLevel = baselineLevel * multiplier
        # print "    {} from {} to {}".format(roofNoMassMaterial.Name,  baselineLevel, measureLevel)
        roofNoMassMaterial.Thermal_Resistance = measureLevel
    theIdf.saveas(newFileName)

# returns a list of materials when provided a list of constructions
def matFromCons(consIn):
    mats = []
    for con in consIn:
        if con.Outside_Layer not in mats:
            mats.append(con.Outside_Layer)
        if con.Layer_2 not in mats:
            mats.append(con.Layer_2)
        if con.Layer_3 not in mats:
            mats.append(con.Layer_3)
        if con.Layer_4 not in mats:
            mats.append(con.Layer_4)
        if con.Layer_5 not in mats:
            mats.append(con.Layer_5)
        if con.Layer_6 not in mats:
            mats.append(con.Layer_6)
        if con.Layer_7 not in mats:
            mats.append(con.Layer_7)
        if con.Layer_8 not in mats:
            mats.append(con.Layer_8)
        if con.Layer_9 not in mats:
            mats.append(con.Layer_9)
    return mats

def measEF01_Fene(oldFileName, newFileName, bldgCode, cityCode, optionCode, direction): #direction is string 'S' 'W' 'E' 'N' or a combination like 'EW'
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'EF01-'+ direction,optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    codeToWin = {'-':'ORIGINAL',
                 'M':'win2157-1505-1504-11339',
                 'N':'win5435-1504-1504-11339',
                 'O':'win102-1504-1504-102',
                 'P':'win5439-1505-1505-14042',
                 'Q':'win6229-1505-1505-14042',
                 'R':'win3412-2520-2520-11339',
                 'S':'win5439-1506-1506-11339',
                 'T':'win5435-1506-1506-11339',
                 'U':'win102-1511-1511-102',
                 'V':'win11338-1506-1506-11338'}
    # now replace the fenestration constructions
    feneDets = theIdf.idfobjects["FenestrationSurface:Detailed".upper()]
    feneConsNames = []
    for feneDet in feneDets:
        if feneDet.Surface_Type == "Window":
            if feneDet.tilt>89 and feneDet.tilt<91:
                # north   0    315 to 45
                # south 180    135 to 225
                # east   90    45 to 135
                # west  270    225 to 315
                if feneDet.azimuth > 315 or feneDet.azimuth < 45:
                    if 'N' in direction:
                        feneDet.Construction_Name = codeToWin[optionCode]
                        feneDet.Frame_and_Divider_Name = 'HighPerfFrame'
                elif feneDet.azimuth > 45 and feneDet.azimuth < 135:
                    if 'E' in direction:
                        feneDet.Construction_Name = codeToWin[optionCode]
                        feneDet.Frame_and_Divider_Name = 'HighPerfFrame'
                elif feneDet.azimuth > 135 and feneDet.azimuth < 225:
                    if 'S' in direction:
                        feneDet.Construction_Name = codeToWin[optionCode]
                        feneDet.Frame_and_Divider_Name = 'HighPerfFrame'
                elif feneDet.azimuth > 225 and feneDet.azimuth < 315:
                    if 'W' in direction:
                        feneDet.Construction_Name = codeToWin[optionCode]
                        feneDet.Frame_and_Divider_Name = 'HighPerfFrame'
    theIdf.saveas(newFileName)

def measDP01_LitShlf(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'DP01',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    # since frame and dividers are not compatible with shelves, they are deleted (they were added with EF01
    feneDets = theIdf.idfobjects["FenestrationSurface:Detailed".upper()]
    for feneDet in feneDets:
        feneDet.Frame_and_Divider_Name = ''
    # added 'rem_FrameOnly' option to assess the impact of just removing the frame and not actually adding the
    # light shelf. If that option gets selected, may need to add some more logic to the selection process. It is
    # intended just as a way to assess the impact of the frame that was added as part of EF01.
    #
    # later removed 'rem_FrameOnly' option since the option made no sense when selected by itself. If the overhang does
    # not get selected, continue to have high performance frames.
    # if optionCode != 'rem_FrameOnly':
    shelfDepthIndicator = float(optionCode)
    dayLtCntrls = theIdf.idfobjects['Daylighting:Controls'.upper()]
    bldgSurfDets = theIdf.idfobjects["BuildingSurface:Detailed".upper()]
    feneSurfs = theIdf.idfobjects['FenestrationSurface:Detailed'.upper()]
    zones = theIdf.idfobjects['Zone'.upper()]
    zoneNames = [zone.Name for zone in zones]
    dayLitZoneNames = [dayLtCntrl.Zone_Name  for dayLtCntrl in dayLtCntrls]
    dayLitZones = [zone for zone in zones if zone.Name in dayLitZoneNames]
    minDistFloorToFeneBot = 0.762    # 30 inches (desk height) from floor
    minDistCeilingToFeneTop = 0.0508 # 2 inches down from ceiling height
    distFloorToShelf = 1.9812   # 6'6" to the midpoint of a window to attach
    feneAltered = []
    feneNameToHeights = {}
    feneNameToZone = {}
    feneNameToWall = {}
    for zone in dayLitZones:
        bldgSurfDetInZone = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name and sf.tilt == 90]
        bldgSurfDetInZoneNames = [sf.Name for sf in bldgSurfDetInZone]
        vertFeneInZone = [fene for fene in feneSurfs if fene.Building_Surface_Name in bldgSurfDetInZoneNames and fene.tilt == 90  and fene.Surface_Type != 'Door']
        # determine floor height
        wallZs = [sf.Vertex_1_Z_coordinate for sf in bldgSurfDetInZone]
        wallZs.extend([sf.Vertex_3_Z_coordinate for sf in bldgSurfDetInZone])
        origFloorHt = min(wallZs)
        ceilingHt = max(wallZs)
        for bldgSurfDet in bldgSurfDetInZone:
            for feneSurf in vertFeneInZone:
                if feneSurf.Building_Surface_Name == bldgSurfDet.Name:
                    if feneSurf.azimuth != 0: # north (don't bother adding exterior light shelves to windows pointing north
                        floorHt = origFloorHt
                        feneAltered.append(feneSurf.Name)
                        feneNameToWall[feneSurf.Name] = bldgSurfDet
                        feneNameToZone[feneSurf.Name] = zone
                        wallWidth = pythagoreanDist(bldgSurfDet.Vertex_1_X_coordinate, bldgSurfDet.Vertex_1_Y_coordinate,bldgSurfDet.Vertex_3_X_coordinate, bldgSurfDet.Vertex_3_Y_coordinate)
                        wallHeight = abs(bldgSurfDet.Vertex_1_Z_coordinate - bldgSurfDet.Vertex_3_Z_coordinate)
                        wallBotHt = min(bldgSurfDet.Vertex_1_Z_coordinate, bldgSurfDet.Vertex_3_Z_coordinate)
                        midPtX = (feneSurf.Vertex_1_X_coordinate + feneSurf.Vertex_3_X_coordinate) / 2
                        midPtY = (feneSurf.Vertex_1_Y_coordinate + feneSurf.Vertex_3_Y_coordinate) / 2
                        oldFeneHeight = abs(feneSurf.Vertex_1_Z_coordinate - feneSurf.Vertex_3_Z_coordinate)
                        oldFeneTop = max(feneSurf.Vertex_1_Z_coordinate,feneSurf.Vertex_3_Z_coordinate)
                        oldFeneBot = min(feneSurf.Vertex_1_Z_coordinate,feneSurf.Vertex_3_Z_coordinate)
                        oldArea = feneSurf.area
                        oldFeneWidth = pythagoreanDist(feneSurf.Vertex_1_X_coordinate, feneSurf.Vertex_1_Y_coordinate,feneSurf.Vertex_3_X_coordinate, feneSurf.Vertex_3_Y_coordinate)
                        # first just try to keep the bottom of the window
                        newLoFeneBot = oldFeneBot #for the lower window keep the bottom at same as original
                        if floorHt != wallBotHt:
                            print 'Bottom of wall does not match floor height. wall {} window {} floorHt {} wallBotHt {}'.format(bldgSurfDet.Name, feneSurf.Name, floorHt, wallBotHt)
                            floorHt = wallBotHt # for just strange case in secondary school the bottom of the wall is not located at the floor. fix for just this surface
                        newShelfHeight = floorHt + distFloorToShelf
                        newLoFeneVertDist = newShelfHeight - newLoFeneBot #hoping this distance works ok for 2/3 of total vertical distance
                        newHiFeneVertDist = 0.5 * newLoFeneVertDist #this should be the other third
                        newTotFeneVertDist = newLoFeneVertDist + newHiFeneVertDist
                        newHiFeneTop = newLoFeneBot + newTotFeneVertDist  #this puts the top portion of the window and double of the height of the bottom portion (i.e. 1/3 of the height)
                        if newHiFeneTop > (ceilingHt - minDistCeilingToFeneTop): #if too tall then make the bottom of the window float instead
                            newHiFeneTop = ceilingHt - minDistCeilingToFeneTop
                            newHiFeneVertDist = newHiFeneTop - newShelfHeight
                            newLoFeneVertDist = 2.0 * newHiFeneVertDist
                            newTotFeneVertDist = newLoFeneVertDist + newHiFeneVertDist
                            newLoFeneBot = newShelfHeight - newLoFeneVertDist
                            if newLoFeneBot < floorHt: # this should not happen but just in case put the shelf height at just 2/3 between the bottom and top
                                print"bottom below floor"
                                newHiFeneTop = oldFeneTop
                                newLoFeneBot = oldFeneBot
                                newShelfHeight = floorHt + (0.667 * (newHiFeneTop - newLoFeneBot))
                                newLoFeneVertDist = newShelfHeight - newLoFeneBot
                                newHiFeneVertDist =  newHiFeneTop - newShelfHeight
                                newTotFeneVertDist = newLoFeneVertDist + newHiFeneVertDist
                        feneNameToHeights[feneSurf.Name] = (newLoFeneBot,newHiFeneTop,floorHt,ceilingHt,newShelfHeight)
                        newFeneWidth = feneSurf.area / newTotFeneVertDist
                        # if newLoFeneBot < wallBotHt:
                        # print 'For window {} newLoFeneBot {}, floorHt {} wallBotHt {}'.format(feneSurf.Name, newLoFeneBot, floorHt, wallBotHt)
                        if newFeneWidth < wallWidth:
                            widthRatio = newFeneWidth/oldFeneWidth
                            # reduce the width and height
                            feneSurf.Vertex_1_X_coordinate = midPtX + (feneSurf.Vertex_1_X_coordinate - midPtX) * widthRatio
                            feneSurf.Vertex_1_Y_coordinate = midPtY + (feneSurf.Vertex_1_Y_coordinate - midPtY) * widthRatio
                            feneSurf.Vertex_2_X_coordinate = midPtX + (feneSurf.Vertex_2_X_coordinate - midPtX) * widthRatio
                            feneSurf.Vertex_2_Y_coordinate = midPtY + (feneSurf.Vertex_2_Y_coordinate - midPtY) * widthRatio
                            feneSurf.Vertex_3_X_coordinate = midPtX + (feneSurf.Vertex_3_X_coordinate - midPtX) * widthRatio
                            feneSurf.Vertex_3_Y_coordinate = midPtY + (feneSurf.Vertex_3_Y_coordinate - midPtY) * widthRatio
                            feneSurf.Vertex_4_X_coordinate = midPtX + (feneSurf.Vertex_4_X_coordinate - midPtX) * widthRatio
                            feneSurf.Vertex_4_Y_coordinate = midPtY + (feneSurf.Vertex_4_Y_coordinate - midPtY) * widthRatio
                            if feneSurf.Vertex_1_Z_coordinate == oldFeneTop:
                                feneSurf.Vertex_1_Z_coordinate = newHiFeneTop
                            else:
                                feneSurf.Vertex_1_Z_coordinate = newLoFeneBot
                            if feneSurf.Vertex_2_Z_coordinate == oldFeneTop:
                                feneSurf.Vertex_2_Z_coordinate = newHiFeneTop
                            else:
                                feneSurf.Vertex_2_Z_coordinate = newLoFeneBot
                            if feneSurf.Vertex_3_Z_coordinate == oldFeneTop:
                                feneSurf.Vertex_3_Z_coordinate = newHiFeneTop
                            else:
                                feneSurf.Vertex_3_Z_coordinate = newLoFeneBot
                            if feneSurf.Vertex_4_Z_coordinate == oldFeneTop:
                                feneSurf.Vertex_4_Z_coordinate = newHiFeneTop
                            else:
                                feneSurf.Vertex_4_Z_coordinate = newLoFeneBot
                            newArea = feneSurf.area
                        else:
                            print "ERROR: WINDOW {} WILL NOT FIT ON WALL. Window width: {} Wall width: {}".format(feneSurf.Name, newFeneWidth, wallWidth)
    # create material and construction for exterior shelf
    shelfMat = theIdf.newidfobject("Material".upper())
    shelfMat.Name = 'qqExtShelfMaterial'
    shelfMat.Roughness = 'MediumRough'
    shelfMat.Thickness = 0.01
    shelfMat.Conductivity = 1.7
    shelfMat.Density = 2000
    shelfMat.Specific_Heat = 800
    shelfMat.Thermal_Absorptance = 0.9
    shelfMat.Solar_Absorptance = 0.3
    shelfMat.Visible_Absorptance = 0.05  # 95% reflectivity
    shelfCons = theIdf.newidfobject("Construction".upper())
    shelfCons.Name = 'qqExtShelfConstruction'
    shelfCons.Outside_Layer = 'qqExtShelfMaterial'
    # get geomtry settings
    isCounterClockwise, startVertex = getGlobalGeometry(theIdf)
    # now split the window into two sections
    for feneSurf in feneSurfs:
        if feneSurf.Name in feneAltered:
            # some math for the depth of the shade
            curAz = feneSurf.azimuth
            curAzRad = math.radians(curAz)
            cosCurAz = math.cos(curAzRad)
            if abs(cosCurAz) < 0.0001:
                cosCurAz = 0.0
            sinCurAz = math.sin(curAzRad)
            if abs(sinCurAz) < 0.0001:
                sinCurAz = 0.0
            # add a new window
            theIdf.copyidfobject(feneSurf)
            feneSurfs[-1].Name = feneSurf.Name + '_Top'
            (newLoFeneBot,newHiFeneTop,floorHt,ceilingHt,newShelfHeight) = feneNameToHeights[feneSurf.Name]
            newHiFeneVertDist = newHiFeneTop - newShelfHeight
            shelfDepthMult = shelfDepthIndicator / 10.0
            depthOfShelf = newHiFeneVertDist * shelfDepthMult
            # print 'depthOfShelf', depthOfShelf
            feneSurfs[-1].View_Factor_to_Ground = -0.0775 * shelfDepthMult + 0.274
            if feneSurf.Vertex_1_Z_coordinate == newHiFeneTop:
                feneSurf.Vertex_1_Z_coordinate = newShelfHeight
            elif feneSurf.Vertex_1_Z_coordinate == newLoFeneBot:
                feneSurfs[-1].Vertex_1_Z_coordinate = newShelfHeight
            if feneSurf.Vertex_2_Z_coordinate == newHiFeneTop:
                feneSurf.Vertex_2_Z_coordinate = newShelfHeight
            elif feneSurf.Vertex_2_Z_coordinate == newLoFeneBot:
                feneSurfs[-1].Vertex_2_Z_coordinate = newShelfHeight
            if feneSurf.Vertex_3_Z_coordinate == newHiFeneTop:
                feneSurf.Vertex_3_Z_coordinate = newShelfHeight
            elif feneSurf.Vertex_3_Z_coordinate == newLoFeneBot:
                feneSurfs[-1].Vertex_3_Z_coordinate = newShelfHeight
            if feneSurf.Vertex_4_Z_coordinate == newHiFeneTop:
                feneSurf.Vertex_4_Z_coordinate = newShelfHeight
            elif feneSurf.Vertex_4_Z_coordinate == newLoFeneBot:
                feneSurfs[-1].Vertex_4_Z_coordinate = newShelfHeight
            # add the actual external shelf
            shade = theIdf.newidfobject("Shading:Zone:Detailed".upper())
            shade.Name = feneSurf.Name + '_ExtShade'
            curBldgSurfDet = feneNameToWall[feneSurf.Name]
            shade.Base_Surface_Name = curBldgSurfDet.Name
            shade.Transmittance_Schedule_Name = ''
            shade.Number_of_Vertices = 4
            # first set the height
            shade.Vertex_1_Z_coordinate = newShelfHeight
            shade.Vertex_4_Z_coordinate = newShelfHeight
            shade.Vertex_2_Z_coordinate = newShelfHeight
            shade.Vertex_3_Z_coordinate = newShelfHeight
            # do the first point
            if isCounterClockwise:
                if startVertex == 'LowerLeftCorner':
                    shade.Vertex_1_X_coordinate = feneSurf.Vertex_3_X_coordinate
                    shade.Vertex_1_Y_coordinate = feneSurf.Vertex_3_Y_coordinate
                    shade.Vertex_2_X_coordinate = feneSurf.Vertex_1_X_coordinate
                    shade.Vertex_2_Y_coordinate = feneSurf.Vertex_1_Y_coordinate
                    shade.Vertex_3_X_coordinate = feneSurf.Vertex_1_X_coordinate + depthOfShelf * sinCurAz
                    shade.Vertex_3_Y_coordinate = feneSurf.Vertex_1_Y_coordinate + depthOfShelf * cosCurAz
                    shade.Vertex_4_X_coordinate = feneSurf.Vertex_3_X_coordinate + depthOfShelf * sinCurAz
                    shade.Vertex_4_Y_coordinate = feneSurf.Vertex_3_Y_coordinate + depthOfShelf * cosCurAz
                else:
                    shade.Vertex_1_X_coordinate = feneSurf.Vertex_3_X_coordinate + depthOfShelf * sinCurAz
                    shade.Vertex_1_Y_coordinate = feneSurf.Vertex_3_Y_coordinate + depthOfShelf * cosCurAz
                    shade.Vertex_2_X_coordinate = feneSurf.Vertex_3_X_coordinate
                    shade.Vertex_2_Y_coordinate = feneSurf.Vertex_3_Y_coordinate
                    shade.Vertex_3_X_coordinate = feneSurf.Vertex_1_X_coordinate
                    shade.Vertex_3_Y_coordinate = feneSurf.Vertex_1_Y_coordinate
                    shade.Vertex_4_X_coordinate = feneSurf.Vertex_1_X_coordinate + depthOfShelf * sinCurAz
                    shade.Vertex_4_Y_coordinate = feneSurf.Vertex_1_Y_coordinate + depthOfShelf * cosCurAz
            else:
                shade.Vertex_1_X_coordinate = feneSurf.Vertex_3_X_coordinate + depthOfShelf * sinCurAz
                shade.Vertex_1_Y_coordinate = feneSurf.Vertex_3_Y_coordinate + depthOfShelf * cosCurAz
                shade.Vertex_2_X_coordinate = feneSurf.Vertex_1_X_coordinate + depthOfShelf * sinCurAz
                shade.Vertex_2_Y_coordinate = feneSurf.Vertex_1_Y_coordinate + depthOfShelf * cosCurAz
                shade.Vertex_3_X_coordinate = feneSurf.Vertex_1_X_coordinate
                shade.Vertex_3_Y_coordinate = feneSurf.Vertex_1_Y_coordinate
                shade.Vertex_4_X_coordinate = feneSurf.Vertex_3_X_coordinate
                shade.Vertex_4_Y_coordinate = feneSurf.Vertex_3_Y_coordinate
            # add the DaylightingDevice:Shelf
            shelf = theIdf.newidfobject("DaylightingDevice:Shelf".upper())
            shelf.Name = feneSurf.Name + '_ExtShelf'
            shelf.Window_Name = feneSurf.Name + '_Top'
            shelf.Inside_Shelf_Name = ''
            shelf.Outside_Shelf_Name = feneSurf.Name + '_ExtShade'
            shelf.Outside_Shelf_Construction_Name = 'qqExtShelfConstruction'
    theIdf.saveas(newFileName)

def getGlobalGeometry(idfVar):
    ggr = idfVar.idfobjects["GlobalGeometryRules".upper()][0]
    vertexDirection = ggr.Vertex_Entry_Direction.upper()
    if vertexDirection == 'CW':
        isCounterClockwise = False
    elif vertexDirection == 'CLOCKWISE':
        isCounterClockwise = False
    else:
        isCounterClockwise = True
    startVertex = ggr.Starting_Vertex_Position
    if startVertex == 'ULC':
        startVertex = 'UpperLeftCorner'
    elif startVertex == 'LLC':
        startVertex = 'LowerLeftCorner'
    elif startVertex == 'URC':
        startVertex = 'UpperRightCorner'
    elif startVertex == 'LRC':
        startVertex = 'LowerRightCorner'
    return isCounterClockwise,startVertex

def pythagoreanDist(ax,ay,bx,by):
    return math.sqrt((ax - bx)**2 + (ay - by)**2)

def measHDE01_Fans(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HDE01',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    adjFanEff(theIdf)
    theIdf.saveas(newFileName)

def adjFanEff(idfVar):
    fanCVs = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    fanVVs = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    fanOns = idfVar.idfobjects['Fan:OnOff'.upper()]
    fanZnExhs = idfVar.idfobjects['Fan:ZoneExhaust'.upper()]
    for fanCV in fanCVs:
        newTotEff,newMotorEff = fanEffAdjust(fanCV.Motor_Efficiency)
        fanCV.Fan_Total_Efficiency = newTotEff
        fanCV.Motor_Efficiency = newMotorEff
    for fanOn in fanOns:
        newTotEff,newMotorEff = fanEffAdjust(fanOn.Motor_Efficiency)
        fanOn.Fan_Total_Efficiency = newTotEff
        fanOn.Motor_Efficiency = newMotorEff
    for fanVV in fanVVs:
        newTotEff,newMotorEff = fanEffAdjust(fanVV.Motor_Efficiency)
        fanVV.Fan_Total_Efficiency = newTotEff
        fanVV.Motor_Efficiency = newMotorEff
    for fanZnExh in fanZnExhs:
        fanZnExh.Fan_Total_Efficiency = 0.70

def fanEffAdjust(origMotorEff):
    if is_number(origMotorEff):
        numOrigMotorEff = float(origMotorEff)
    else:
        numOrigMotorEff = 0.855
    newMotorEff = numOrigMotorEff + 0.022
    newImplrEff = 0.88 * 0.95
    newTotEff = newImplrEff * newMotorEff
    if newTotEff < 0.7:
        newTotEff = 0.7
    return newTotEff,newMotorEff


def measHDP05_DuctPrs(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HDP05',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    percReduct = "50" # just assume the highest level of pressure reduction
    multiplier = 1.0 - float(percReduct)/100.0
    extFractCentral = 0.584
    extFractRooftop = 0.487
    fanTypes = ["Fan:ConstantVolume","Fan:VariableVolume","Fan:OnOff"]
    for fanType in fanTypes:
        fans = theIdf.idfobjects[fanType.upper()]
        for fan in fans:
            pressRise = float(fan.Pressure_Rise)
            if pressRise > 498: # only do this measure for systems over 2" pressure rise which excludes fan coils and exhaust systems
                if pressRise > 996: # for central systems make one adjustment
                    fan.Pressure_Rise = pressRise * (1 - extFractCentral) + pressRise * extFractCentral * multiplier
                else: # for rooftop system make a different adjustment
                    fan.Pressure_Rise = pressRise * (1 - extFractRooftop) + pressRise * extFractRooftop * multiplier
    theIdf.saveas(newFileName)


def measHS39_EvapCl(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS39','')
    adjustTransformerCapacity(theIdf,oldFileName)
    addIndEvap(theIdf)
    addDirEvap(theIdf)
    fixHeatDesSupAirTemp(theIdf)
    theIdf.saveas(newFileName)

def addIndEvap(idfVar):
    alhOAsyss = idfVar.idfobjects['AirLoopHVAC:OutdoorAirSystem'.upper()]
    alhOAsysEqs = idfVar.idfobjects['AirLoopHVAC:OutdoorAirSystem:EquipmentList'.upper()]
    alhCntrlLsts = idfVar.idfobjects['AirLoopHVAC:ControllerList'.upper()]
    evapInds = idfVar.idfobjects['EvaporativeCooler:Indirect:ResearchSpecial'.upper()]
    hxA2As = idfVar.idfobjects['HEATEXCHANGER:AIRTOAIR:SENSIBLEANDLATENT']
    hxA2AexhAirInNms = [a2a.Exhaust_Air_Inlet_Node_Name for a2a in hxA2As]
    oaNodes = idfVar.idfobjects['OutdoorAir:Node'.upper()]
    stPtMnMixAirs = idfVar.idfobjects['SetpointManager:MixedAir'.upper()]
    # stPtMnSzCls = idfVar.idfobjects['SetpointManager:SingleZone:Cooling'.upper()]
    stPtMnSchs = idfVar.idfobjects['SetpointManager:Scheduled'.upper()]
    stPtNds = findSetPointManagerNodes(idfVar)
    createAlways13 = False
    for alhOAsys in alhOAsyss:
        for alhOAsysEq in alhOAsysEqs:
            if alhOAsys.Outdoor_Air_Equipment_List_Name == alhOAsysEq.Name:
                cntrlOA = findControllerOutsideAir(idfVar,alhOAsys.Controller_List_Name)
                oaMix = findOutdoorAirMixer(idfVar,alhOAsysEq.Name)
                fanType,fanNearBy = findFanNear(idfVar,alhOAsys.Name)
                alHvac = findAirLoopHVAC(idfVar,alhOAsys.Name)
                # print cntrlOA
                prependFieldValue(alhOAsysEq,'IndEvapCool_' + alhOAsys.Name)
                prependFieldValue(alhOAsysEq,'EvaporativeCooler:Indirect:ResearchSpecial')
                # appendFieldValue(alhOAsysEq,'EvaporativeCooler:Indirect:ResearchSpecial')
                # appendFieldValue(alhOAsysEq,'IndEvapCool_' + alhOAsys.Name)
                idfVar.newidfobject('EvaporativeCooler:Indirect:ResearchSpecial'.upper())
                evapInds[-1].Name = 'IndEvapCool_' + alhOAsys.Name
                evapInds[-1].Availability_Schedule_Name = 'qqAlwaysOn2'
                evapInds[-1].Cooler_Wetbulb_Design_Effectiveness = 0.85
                evapInds[-1].Recirculating_Water_Pump_Design_Power = 30.0
                evapInds[-1].Secondary_Air_Design_Flow_Rate = 'Autosize'
                evapInds[-1].Secondary_Air_Fan_Design_Power = 'Autosize'
                evapInds[-1].Secondary_Air_Fan_Sizing_Specific_Power = 179
                evapInds[-1].Primary_Air_Inlet_Node_Name = oaMix.Outdoor_Air_Stream_Node_Name
                evapInds[-1].Primary_Air_Outlet_Node_Name = 'EvapCool_Outlet_' + alhOAsys.Name
                evapInds[-1].Primary_Design_Air_Flow_Rate = 'Autosize'
                evapInds[-1].Dewpoint_Effectiveness_Factor = 0.9
                evapInds[-1].Secondary_Air_Inlet_Node_Name = 'IndEvapCool_Outdoor_' + alhOAsys.Name
                evapInds[-1].Secondary_Air_Outlet_Node_Name = 'IndEvapCool_OutdoorOut_' + alhOAsys.Name
                evapInds[-1].Sensor_Node_Name = 'EvapCool_Outlet_' + alhOAsys.Name
#                if oaMix.Relief_Air_Stream_Node_Name not in hxA2AexhAirInNms:
#                    evapInds[-1].Relief_Air_Inlet_Node_Name = oaMix.Relief_Air_Stream_Node_Name
#                else:
#                    evapInds[-1].Relief_Air_Inlet_Node_Name = ''
                evapInds[-1].Relief_Air_Inlet_Node_Name = '' #fix this since causes problems when combined with other measures.
                evapInds[-1].Water_Supply_Storage_Tank_Name = ''
                evapInds[-1].Drift_Loss_Fraction = 0.2
                evapInds[-1].Blowdown_Concentration_Ratio = 3
                # now change the OutdoorAir:Mixer to use the new node
                oaMix.Outdoor_Air_Stream_Node_Name = 'EvapCool_Outlet_' + alhOAsys.Name
                # add OutdoorAir:Node
                idfVar.newidfobject('OutdoorAir:Node'.upper())
                oaNodes[-1].Name = 'IndEvapCool_Outdoor_' + alhOAsys.Name
                oaNodes[-1].Height_Above_Ground = -1
##                #add SetpointManager:MixedAir
##                idfVar.newidfobject('SetpointManager:MixedAir'.upper())
##                stPtMnMixAirs[-1].Name = 'IndEvapCool_StPtMn_' + alhOAsys.Name
##                stPtMnMixAirs[-1].Control_Variable = 'Temperature'
##                stPtMnMixAirs[-1].Reference_Setpoint_Node_Name = alHvac.Supply_Side_Outlet_Node_Names  # was fanNearBy.Air_Outlet_Node_Name
##                stPtMnMixAirs[-1].Fan_Inlet_Node_Name = fanNearBy.Air_Inlet_Node_Name
##                stPtMnMixAirs[-1].Fan_Outlet_Node_Name = fanNearBy.Air_Outlet_Node_Name
##                stPtMnMixAirs[-1].Setpoint_Node_or_NodeList_Name = 'EvapCool_Outlet_' + alhOAsys.Name
##                # check if a set point manager exists that sets alHvac.Supply_Side_Outlet_Node_Names
##                if alHvac.Supply_Side_Outlet_Node_Names.upper() not in stPtNds: #should only occur for high rise residential
##                    #print "NOT FOUND IN SET POINT MANAGERS: ",alHvac.Supply_Side_Outlet_Node_Names
##                    idfVar.newidfobject('SetpointManager:Scheduled'.upper())
##                    stPtMnSchs[-1].Name = 'IndEvapCool_StPtMn_Outlet_' + alhOAsys.Name
##                    stPtMnSchs[-1].Control_Variable = 'Temperature'
##                    stPtMnSchs[-1].Schedule_Name = 'qqAlways13'
##                    stPtMnSchs[-1].Setpoint_Node_or_NodeList_Name = alHvac.Supply_Side_Outlet_Node_Names
##                    createAlways13 = True
                # SETPOINTMANAGER:OUTDOORAIRPRETREAT
                stPtMnOAPre = idfVar.newidfobject('SETPOINTMANAGER:OUTDOORAIRPRETREAT'.upper())
                stPtMnOAPre.Name = 'IndEvapCool_StPtMnOAPre_' + alhOAsys.Name
                stPtMnOAPre.Control_Variable = 'Temperature'
                stPtMnOAPre.Minimum_Setpoint_Temperature = -99
                stPtMnOAPre.Maximum_Setpoint_Temperature = 99
                stPtMnOAPre.Minimum_Setpoint_Humidity_Ratio = 1e-06
                stPtMnOAPre.Maximum_Setpoint_Humidity_Ratio = 1.0
                stPtMnOAPre.Reference_Setpoint_Node_Name = oaMix.Mixed_Air_Node_Name
                stPtMnOAPre.Mixed_Air_Stream_Node_Name = oaMix.Mixed_Air_Node_Name
                stPtMnOAPre.Outdoor_Air_Stream_Node_Name = 'EvapCool_Outlet_' + alhOAsys.Name
                stPtMnOAPre.Return_Air_Stream_Node_Name = oaMix.Return_Air_Stream_Node_Name
                stPtMnOAPre.Setpoint_Node_or_NodeList_Name = 'EvapCool_Outlet_' + alhOAsys.Name
                # check if a set point manager exists that sets alHvac.Supply_Side_Outlet_Node_Names
                if oaMix.Mixed_Air_Node_Name.upper() not in stPtNds: #should only occur for high rise residential
                    # print "NOT FOUND IN SET POINT MANAGERS: ",alHvac.Supply_Side_Outlet_Node_Names
                    idfVar.newidfobject('SetpointManager:Scheduled'.upper())
                    stPtMnSchs[-1].Name = 'IndEvapCool_StPtMn_Outlet_' + alhOAsys.Name
                    stPtMnSchs[-1].Control_Variable = 'Temperature'
                    stPtMnSchs[-1].Schedule_Name = 'qqAlways13'
                    stPtMnSchs[-1].Setpoint_Node_or_NodeList_Name = oaMix.Mixed_Air_Node_Name
                    createAlways13 = True
    alwaysOneSchObj = idfVar.newidfobject("Schedule:Compact".upper())
    alwaysOneSchObj.Name = "qqAlwaysOn2"
    alwaysOneSchObj.Schedule_Type_Limits_Name = "Any Number"
    alwaysOneSchObj.Field_1 = "Through: 12/31"
    alwaysOneSchObj.Field_2 = "For: AllDays"
    alwaysOneSchObj.Field_3 = "Until: 24:00"
    alwaysOneSchObj.Field_4 = "1.0"
    if createAlways13:
        always13SchObj = idfVar.newidfobject("Schedule:Compact".upper())
        always13SchObj.Name = "qqAlways13"
        always13SchObj.Schedule_Type_Limits_Name = "Any Number"
        always13SchObj.Field_1 = "Through: 12/31"
        always13SchObj.Field_2 = "For: AllDays"
        always13SchObj.Field_3 = "Until: 24:00"
        always13SchObj.Field_4 = "13.0"

def fixHeatDesSupAirTemp(idfVar):
    sizingSystems = idfVar.idfobjects['Sizing:System'.upper()]
    sizSysNms = [s.AirLoop_Name for s in sizingSystems]
    stPtSchs = idfVar.idfobjects['SetpointManager:Scheduled'.upper()]
    nodeTostPtSchs = {s.Setpoint_Node_or_NodeList_Name:s.Schedule_Name for s in stPtSchs}
    airLpHvacs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    for airLpHvac in airLpHvacs:
        supOutNdNm = airLpHvac.Supply_Side_Outlet_Node_Names
        if supOutNdNm in nodeTostPtSchs:
            schNm = nodeTostPtSchs[supOutNdNm]
            isAlways,schVal = getValIfAlwaysSchedule(idfVar,schNm)
            if isAlways:
                if airLpHvac.Name in sizSysNms:
                    for sizSys in sizingSystems:
                        if sizSys.AirLoop_Name == airLpHvac.Name:
                            if float(sizSys.Central_Heating_Design_Supply_Air_Temperature) < schVal:
                                sizSys.Central_Heating_Design_Supply_Air_Temperature = schVal

def getValIfAlwaysSchedule(idfVar,nameOfSchedule):
    sch = idfVar.getobject('Schedule:Compact'.upper(),nameOfSchedule)
    if sch.Field_1.lower() == 'through: 12/31':
        if sch.Field_2.lower() == 'for: alldays':
            if sch.Field_3.lower() == 'until: 24:00':
                return True, float(sch.Field_4)
    return False,0.0

def findSetPointManagerNodes(idfVar):
    stPtMnSzRhs = idfVar.idfobjects['SetpointManager:SingleZone:Reheat'.upper()]
    stPtMnSzRhStPtNds = [stPt.Setpoint_Node_or_NodeList_Name for stPt in stPtMnSzRhs]
    stPtMnOaRsts = idfVar.idfobjects['SetpointManager:OutdoorAirReset'.upper()]
    stPtMnOaRstStPtNds = [stPt.Setpoint_Node_or_NodeList_Name for stPt in stPtMnOaRsts]
    stPtMnSchs = idfVar.idfobjects['SetpointManager:Scheduled'.upper()]
    stPtMnSchStPtNds = [stPt.Setpoint_Node_or_NodeList_Name for stPt in stPtMnSchs]
    stPtMnWrmTmpFlws = idfVar.idfobjects['SetpointManager:WarmestTemperatureFlow'.upper()]
    stPtMnWrmTmpFlwStPtNds = [stPt.Setpoint_Node_or_NodeList_Name for stPt in stPtMnWrmTmpFlws]
    stPtMnMxdAirs = idfVar.idfobjects['SetpointManager:MixedAir'.upper()]
    stPtMnMxdAirsStPtNds = [stPt.Setpoint_Node_or_NodeList_Name for stPt in stPtMnMxdAirs]
    stPtNds = stPtMnSzRhStPtNds + stPtMnOaRstStPtNds + stPtMnSchStPtNds + stPtMnWrmTmpFlwStPtNds + stPtMnMxdAirsStPtNds
    stPtNdsUpper = [nn.upper() for nn in stPtNds]
    return stPtNdsUpper


def findControllerOutsideAir(idfVar,cntrlListName):
    alhCntrlLsts = idfVar.idfobjects['AirLoopHVAC:ControllerList'.upper()]
    cntrlOAs = idfVar.idfobjects['Controller:OutdoorAir'.upper()]
    foundCntrlOaName = ''
    for alhCntrlLst in alhCntrlLsts:
        if alhCntrlLst.Name == cntrlListName:
            if alhCntrlLst.Controller_1_Object_Type == 'Controller:OutdoorAir':
                foundCntrlOaName = alhCntrlLst.Controller_1_Name
            elif alhCntrlLst.Controller_2_Object_Type == 'Controller:OutdoorAir':
                foundCntrlOaName = alhCntrlLst.Controller_2_Name
            elif alhCntrlLst.Controller_3_Object_Type == 'Controller:OutdoorAir':
                foundCntrlOaName = alhCntrlLst.Controller_3_Name
    if foundCntrlOaName != '':
        for cntrlOA in cntrlOAs:
            if cntrlOA.Name == foundCntrlOaName:
                return cntrlOA
    print 'findControllerOutsideAir - NOT FOUND FROM: ',cntrlListName
    return 'NotFound'

def findOutdoorAirMixer(idfVar,oaEquipListName):
    alhOAsysEqs = idfVar.idfobjects['AirLoopHVAC:OutdoorAirSystem:EquipmentList'.upper()]
    oaMixrs = idfVar.idfobjects['OutdoorAir:Mixer'.upper()]
    foundOAMixName = ''
    for alhOAsysEq in alhOAsysEqs:
        if alhOAsysEq.Name == oaEquipListName:
            if alhOAsysEq.Component_1_Object_Type == 'OutdoorAir:Mixer':
                foundOAMixName = alhOAsysEq.Component_1_Name
            elif alhOAsysEq.Component_2_Object_Type == 'OutdoorAir:Mixer':
                foundOAMixName = alhOAsysEq.Component_2_Name
            elif alhOAsysEq.Component_3_Object_Type == 'OutdoorAir:Mixer':
                foundOAMixName = alhOAsysEq.Component_3_Name
    if foundOAMixName != '':
        for oaMixr in oaMixrs:
            if oaMixr.Name == foundOAMixName:
                #print oaMixr
                return oaMixr
    print 'findOutdoorAirMixer - NOT FOUND FROM: ',cntrlListName
    return 'NotFound'

def findFanNear(idfVar, nameOnBranch):
    brnchs = idfVar.idfobjects['Branch'.upper()]
    fanCVs = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    fanVVs = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    fanOnOffs = idfVar.idfobjects['Fan:OnOff'.upper()]
    fanCmpMdls = idfVar.idfobjects['Fan:ComponentModel'.upper()]
    foundBrnchName =''
    foundFanName = ''
    foundFanType = ''
    for brnch in brnchs:
        for fldNm in brnch.fieldnames:
            if brnch[fldNm] and 'Name' in fldNm:
                if brnch[fldNm] == nameOnBranch:
                    foundBrnchName = brnch.Name
                    break
                    #print brnch
        if foundBrnchName:
            #print nameOnBranch,foundBrnchName
            fldVals = [brnch[fld] for fld in brnch.fieldnames if brnch[fld]]
            for i,fldVal in enumerate(fldVals):
                if 'Fan:' in fldVal:
                    foundFanName = fldVals[i + 1]
                    break
                elif fldVal == 'AirLoopHVAC:UnitaryHeatPump:WaterToAir':
                    obj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper(),fldVals[i + 1])
                    foundFanName = obj.Supply_Air_Fan_Name
                elif fldVal == 'AirLoopHVAC:Unitary:Furnace:HeatCool':
                    obj = idfVar.getobject('AirLoopHVAC:Unitary:Furnace:HeatCool'.upper(),fldVals[i + 1])
                    foundFanName = obj.Supply_Fan_Name
                elif fldVal == 'AirLoopHVAC:UnitaryHeatCool':
                    obj = idfVar.getobject('AirLoopHVAC:UnitaryHeatCool'.upper(),fldVals[i + 1])
                    foundFanName = obj.Supply_Fan_Name
                elif fldVal == 'AirLoopHVAC:UnitaryHeatPump:AirToAir':
                    obj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper(),fldVals[i + 1])
                    foundFanName = obj.Supply_Air_Fan_Name
        if foundFanName:
            break
    if foundFanName:
        for fanCV in fanCVs:
            if fanCV.Name == foundFanName:
                foundFanObj = fanCV
                foundFanType = 'Fan:ConstantVolume'
                break
        if not foundFanType:
            for fanVV in fanVVs:
                if fanVV.Name == foundFanName:
                    foundFanObj = fanVV
                    foundFanType = 'Fan:VariableVolume'
                    break
        if not foundFanType:
            for fanOnOff in fanOnOffs:
                if fanOnOff.Name == foundFanName:
                    foundFanObj = fanOnOff
                    foundFanType = 'Fan:OnOff'
                    break
        if not foundFanType:
            for fanCmpMdl in fanCmpMdls:
                if fanCmpMdl.Name == foundFanName:
                    foundFanObj = fanCmpMdl
                    foundFanType = 'Fan:ComponentModel'
                    break
    else:
        print nameOnBranch, "  ---  NO FAN FOUND"
    if foundFanType:
        return foundFanType, foundFanObj
    else:
        print nameOnBranch, "  ---  FAN TYPE NOT DETERMINED"
        return '',''

def findAirLoopHVAC(idfVar,nameOnBranch):
    #print "looking for air loop related to: ", nameOnBranch
    brnchs = idfVar.idfobjects['Branch'.upper()]
    brnchLsts = idfVar.idfobjects['BranchList'.upper()]
    alHvacs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    foundBrnchName =''
    foundBrnchLstName = ''
    isFoundAlHvac = False
    for brnch in brnchs:
        for fldNm in brnch.fieldnames:
            if brnch[fldNm] and 'Name' in fldNm:
                if brnch[fldNm] == nameOnBranch:
                    foundBrnchName = brnch.Name
                    #print brnch.Name
                    break
        if foundBrnchName:
            for brnchLst in brnchLsts:
                for fldNm in brnchLst.fieldnames:
                    if brnchLst[fldNm]:
                        if brnchLst[fldNm] == foundBrnchName:
                            foundBrnchLstName = brnchLst.Name
                            #print brnchLst.Name
                            break
                if foundBrnchLstName:
                    break
        if foundBrnchLstName:
            for alHvac in alHvacs:
                if alHvac.Branch_List_Name == foundBrnchLstName:
                    foundAirLoopHvac = alHvac
                    #print foundAirLoopHvac.Name
                    isFoundAlHvac = True
                    break
        if isFoundAlHvac:
            break
    if isFoundAlHvac:
        #print nameOnBranch, ' --- ', foundAirLoopHvac.Name
        return foundAirLoopHvac
    else:
        print nameOnBranch, ' --- NO AIRLOOPHVAC FOUND'
        return ''


    return foundAirLoopHvac


def addDirEvap(idfVar):
    # presumes that AddIndEvap has already been called
    alhOAsyss = idfVar.idfobjects['AirLoopHVAC:OutdoorAirSystem'.upper()]
    alhOAsysEqs = idfVar.idfobjects['AirLoopHVAC:OutdoorAirSystem:EquipmentList'.upper()]
    evapDirs = idfVar.idfobjects['EvaporativeCooler:Direct:ResearchSpecial'.upper()]
    for alhOAsys in alhOAsyss:
        for alhOAsysEq in alhOAsysEqs:
            if alhOAsys.Outdoor_Air_Equipment_List_Name == alhOAsysEq.Name:
                prependFieldValue(alhOAsysEq,'DirEvapCool_' + alhOAsys.Name)
                prependFieldValue(alhOAsysEq,'EvaporativeCooler:Direct:ResearchSpecial')
                # this first six field values are in the wrong order so need to rearrange them (swapping first and third)
                # but this doesn't make sense if the third object is the OA mixer
                if alhOAsysEq.Component_3_Object_Type != 'OutdoorAir:Mixer':
                    compTypeSwap = alhOAsysEq.Component_3_Object_Type
                    compNameSwap = alhOAsysEq.Component_3_Name
                    alhOAsysEq.Component_3_Object_Type = alhOAsysEq.Component_1_Object_Type
                    alhOAsysEq.Component_3_Name = alhOAsysEq.Component_1_Name
                    alhOAsysEq.Component_1_Object_Type = compTypeSwap
                    alhOAsysEq.Component_1_Name = compNameSwap
                # another case is when the indirect evap is the second item in the list then just swap the first two
                elif alhOAsysEq.Component_2_Object_Type == 'EvaporativeCooler:Indirect:ResearchSpecial':
                    compTypeSwap = alhOAsysEq.Component_2_Object_Type
                    compNameSwap = alhOAsysEq.Component_2_Name
                    alhOAsysEq.Component_2_Object_Type = alhOAsysEq.Component_1_Object_Type
                    alhOAsysEq.Component_2_Name = alhOAsysEq.Component_1_Name
                    alhOAsysEq.Component_1_Object_Type = compTypeSwap
                    alhOAsysEq.Component_1_Name = compNameSwap
                idfVar.newidfobject('EvaporativeCooler:Direct:ResearchSpecial'.upper())
                # get the indirect evap cooler object
                evapInd = idfVar.getobject('EvaporativeCooler:Indirect:ResearchSpecial'.upper(),'IndEvapCool_' + alhOAsys.Name)
                # modify the direct evap cooler parameters
                evapDirs[-1].Name = 'DirEvapCool_' + alhOAsys.Name
                evapDirs[-1].Availability_Schedule_Name = 'qqAlwaysOn2'
                evapDirs[-1].Cooler_Design_Effectiveness = 0.9
                evapDirs[-1].Recirculating_Water_Pump_Design_Power = 30
                evapDirs[-1].Air_Inlet_Node_Name = 'EvapCool_Between_' + alhOAsys.Name
                evapDirs[-1].Air_Outlet_Node_Name = evapInd.Primary_Air_Outlet_Node_Name
                evapDirs[-1].Sensor_Node_Name = evapInd.Primary_Air_Outlet_Node_Name
                evapDirs[-1].Water_Supply_Storage_Tank_Name = ''
                evapDirs[-1].Drift_Loss_Fraction = 0.0
                evapDirs[-1].Blowdown_Concentration_Ratio = 3
                # chagne the outlet node on the indirect unit
                evapInd.Primary_Air_Outlet_Node_Name = 'EvapCool_Between_' + alhOAsys.Name



def measHV17_DCV(oldFileName, newFileName, bldgCode, cityCode, optionCode, oaMethod,setPt):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HV17-' + str(setPt),'')
    adjustTransformerCapacity(theIdf,oldFileName)
    addPeopleToUnoccCondZones(theIdf)
    adjustDSOAtoUsePeople(theIdf)
    addZoneAirContaminantBalance(theIdf)
    addSchedulesHV17(theIdf,setPt)
    addContaminantControllers(theIdf)
    addGenericDSZADHt10(theIdf)
    modifyOrAddCtrMechVentHV17(theIdf,oaMethod)
    adjustControllerOutdoorAir(theIdf) #this must be after modifyOrAddCtrMechVent
    theIdf.saveas(newFileName)

def addPeopleToUnoccCondZones(idfVar):
    """
    Add people to zones that are served by an HVAC system but are unoccupied.
    This can be applied to the baseline and measure cases
    """
    zones = idfVar.idfobjects['Zone'.upper()]
    peoples = idfVar.idfobjects['People'.upper()]
    peopleZoneNames = [people.Zone_or_ZoneList_Name for people in peoples]
    zoneToSys = associateZoneWithSys(idfVar)
    zoneNamesWithSys = zoneToSys.keys()
    zoneNamesWithSysWithoutPeople = [zone.Name for zone in zones if zone.Name not in peopleZoneNames and zone.Name in zoneNamesWithSys]
    #print "Zones without people and part of systems: ", zoneNamesWithSysWithoutPeople
    for zone in zones:
        if zone.Name in zoneNamesWithSysWithoutPeople:
            idfVar.newidfobject('People'.upper())
            peoples[-1].Name = 'People '+ zone.Name
            peoples[-1].Zone_or_ZoneList_Name = zone.Name
            peoples[-1].Number_of_People_Schedule_Name = peoples[0].Number_of_People_Schedule_Name #use same schedule as the first People object
            peoples[-1].Number_of_People_Calculation_Method = 'People'
            peoples[-1].Number_of_People = 0.01 #put in a 1/100 of a person, it does not matter how much as long as it is not zero
            peoples[-1].Fraction_Radiant = 0.3
    #make sure all people schedules have an activity schedule to avoid errors.
    for people in peoples:
        if not people.Activity_Level_Schedule_Name:
            people.Activity_Level_Schedule_Name = 'qqActivitySch'

def adjustDSOAtoUsePeople(idfVar):
        ctrlMechVents = idfVar.idfobjects['Controller:MechanicalVentilation'.upper()]
        sizingZones = idfVar.idfobjects['Sizing:Zone'.upper()]
        dsoaNameToZoneName = {sz.Design_Specification_Outdoor_Air_Object_Name:sz.Zone_or_ZoneList_Name for sz in sizingZones}
        #add the DSOAs that occur in ctrlMechVent
        prevFieldValue = ''
        for ctrlMechVent in ctrlMechVents:
            flds = ctrlMechVent.fieldnames
            for i, fieldname in enumerate(flds):
                if 'Design_Specification_Outdoor_Air_Object_Name' in fieldname and ctrlMechVent[fieldname]:
                    try:
                        dsoaNameToZoneName[ctrlMechVent[fieldname]] = prevFieldValue
                    except:
                        print 'NameError ',i,fieldname,ctrlMechVent[fieldname]
                prevFieldValue = ctrlMechVent[fieldname]

        DSOAs = idfVar.idfobjects['DesignSpecification:OutdoorAir'.upper()]
        DSOAnames = [DSOA.Name for DSOA in DSOAs]
        zonePeopleCount = peopleCountInZone(idfVar)
        zoneAreaPerZone = areaInZone(idfVar)
        for DSOA in DSOAs:
            curZoneName = dsoaNameToZoneName[DSOA.Name]
            try:
                curNumPeople = float(zonePeopleCount[curZoneName])
            except:
                curNumPeople = 0
            try:
                curZoneArea = float(zoneAreaPerZone[curZoneName])
            except:
                curZoneArea = 0
            try:
                dsoaFlowPerArea = float(DSOA.Outdoor_Air_Flow_per_Zone_Floor_Area)
            except:
                dsoaFlowPerArea = 0
            try:
                dsoaFlowPerZone = float(DSOA.Outdoor_Air_Flow_per_Zone)
            except:
                dsoaFlowPerZone = 0
            try:
                dsoaFlowPerPerson = float(DSOA.Outdoor_Air_Flow_per_Person)
            except:
                dsoaFlowPerPerson = 0
            #print "DSOA: ", DSOA.Name, " meth: ",DSOA.Outdoor_Air_Method, " prsn: ", DSOA.Outdoor_Air_Flow_per_Person, " area: ",DSOA.Outdoor_Air_Flow_per_Zone_Floor_Area, " zone: ",DSOA.Outdoor_Air_Flow_per_Zone, " ach: ", DSOA.Outdoor_Air_Flow_Air_Changes_per_Hour
            if DSOA.Outdoor_Air_Method.lower() == "flow/area":
                flowSI = dsoaFlowPerArea * curZoneArea
            elif DSOA.Outdoor_Air_Method.lower() == "flow/zone":
                flowSI = dsoaFlowPerZone
            elif DSOA.Outdoor_Air_Method.lower() == 'sum':
                flowSI =  dsoaFlowPerZone + dsoaFlowPerArea * curZoneArea + dsoaFlowPerPerson * curNumPeople
            else:
                print "Unknown DSOA method: ", DSOA.Outdoor_Air_Method.lower()
            flowIP = flowSI * 2118.88 # convert m3/s to ft3/min
            curZoneAreaIP = curZoneArea * 10.764 # convert m2 to ft2
            minDiff = 1.0E10
            for perPerson in [5, 7.5, 10, 20]:
                for perArea in [0.06, 0.12, 0.18]:
                    possFlow = curNumPeople * perPerson + curZoneAreaIP * perArea
                    diff = abs(possFlow - flowIP)
                    if diff < minDiff:
                        minDiff = diff
                        minPerPerson = perPerson
                        minPerArea = perArea
                        minPossFlow = possFlow
            minPerPersonSI  = minPerPerson / 2118.88
            if curNumPeople>0:
                newFlowAfterPeople = flowIP - curNumPeople * minPerPerson
                newFlowPerArea = newFlowAfterPeople / curZoneAreaIP
                newFlowAfterPeopleSI = newFlowAfterPeople / 2118.88
                newFlowPerAreaSI = newFlowAfterPeopleSI / curZoneArea
            else:
                if curZoneAreaIP > 0:
                    newFlowPerArea = flowIP/curZoneAreaIP
                    newFlowPerAreaSI = flowSI/curZoneArea
                else:
                    newFlowPerAreaSI = flowSI
                    newFlowPerArea = -999
            #print "Which airflow: ", DSOA.Name, flowIP, minDiff, curNumPeople, curZoneAreaIP, minPerPerson, minPerArea, newFlowPerArea
            #if no airflow per person put in tiny amount
            if minPerPersonSI == 0.0:
                minPerPersonSI = 0.0001
            #make sure this is never negative
            if newFlowPerAreaSI < 0:
                newFlowPerAreaSI = 0.0
            #set the values for the DSOA objects
            DSOA.Outdoor_Air_Method = 'sum'
            DSOA.Outdoor_Air_Flow_per_Person = minPerPersonSI
            DSOA.Outdoor_Air_Flow_per_Zone_Floor_Area = newFlowPerAreaSI
            DSOA.Outdoor_Air_Flow_per_Zone = 0.0

def addZoneAirContaminantBalance(idfVar):
    #add ZoneAirContaminantBalance
    ZACBset = idfVar.newidfobject('ZoneAirContaminantBalance'.upper())
    ZACBset.Carbon_Dioxide_Concentration = 'Yes'
    ZACBset.Outdoor_Carbon_Dioxide_Schedule_Name = 'qqOutdoorCO2'

def addSchedulesHV17(idfVar,setPt):
    co2OutdoorSchObj = idfVar.newidfobject("Schedule:Compact".upper())
    co2OutdoorSchObj.Name = "qqOutdoorCO2"
    co2OutdoorSchObj.Schedule_Type_Limits_Name = "Any Number"
    co2OutdoorSchObj.Field_1 = "Through: 12/31"
    co2OutdoorSchObj.Field_2 = "For: AllDays"
    co2OutdoorSchObj.Field_3 = "Until: 24:00"
    co2OutdoorSchObj.Field_4 = "400.0"
    co2SetPtSchObj = idfVar.newidfobject("Schedule:Compact".upper())
    co2SetPtSchObj.Name = "qqCO2setpoint"
    co2SetPtSchObj.Schedule_Type_Limits_Name = "Any Number"
    co2SetPtSchObj.Field_1 = "Through: 12/31"
    co2SetPtSchObj.Field_2 = "For: AllDays"
    co2SetPtSchObj.Field_3 = "Until: 24:00"
    co2SetPtSchObj.Field_4 = setPt
    addAlways0(idfVar)
    addAlways1(idfVar)
    activitySchObj = idfVar.newidfobject("Schedule:Compact".upper())
    activitySchObj.Name = "qqActivitySch"
    activitySchObj.Schedule_Type_Limits_Name = "Any Number"
    activitySchObj.Field_1 = "Through: 12/31"
    activitySchObj.Field_2 = "For: AllDays"
    activitySchObj.Field_3 = "Until: 24:00"
    activitySchObj.Field_4 = "120.0"  #most common value in other files


def addContaminantControllers(idfVar):
    zones = idfVar.idfobjects["Zone".upper()]
    contamControls = idfVar.idfobjects["ZoneControl:ContaminantController".upper()]
    for zone in zones:
        idfVar.newidfobject("ZoneControl:ContaminantController".upper())
        contamControls[-1].Name = 'ContamControl_' + zone.Name
        contamControls[-1].Controlled_Zone_Name = zone.Name
        contamControls[-1].Carbon_Dioxide_Control_Availability_Schedule_Name = "qqAlways_1"
        contamControls[-1].Carbon_Dioxide_Setpoint_Schedule_Name = "qqCO2setpoint"

def adjustControllerOutdoorAir(idfVar):
    ctrlOAs = idfVar.idfobjects["Controller:OutdoorAir".upper()]
    for ctrlOA in ctrlOAs:
        #print ctrlOA.fieldnames
        ctrlOA.Minimum_Outdoor_Air_Flow_Rate = 0.0
        ctrlOA.Economizer_Minimum_Limit_Dry_Bulb_Temperature = ''
        ctrlOA.Minimum_Outdoor_Air_Schedule_Name = "qqAlways_0"
        if not ctrlOA.Mechanical_Ventilation_Controller_Name: #if blank
            ctrlOA.Mechanical_Ventilation_Controller_Name = 'mechVent_' + ctrlOA.Name


def addGenericDSZADHt10(idfVar):
    genDSZAD = idfVar.newidfobject("DesignSpecification:ZoneAirDistribution".upper())
    genDSZAD.Name = 'qqDesSpecZnAirDist10'
    genDSZAD.Zone_Air_Distribution_Effectiveness_in_Cooling_Mode = 1.0
    genDSZAD.Zone_Air_Distribution_Effectiveness_in_Heating_Mode = 1.0

def modifyOrAddCtrMechVentHV17(idfVar,methodOA):
    ctrlMechVents = idfVar.idfobjects["Controller:MechanicalVentilation".upper()]
    ctrlMechVentNms = [cmv.Name for cmv in ctrlMechVents]
    zones = idfVar.idfobjects['Zone'.upper()]
    ctrlOAs = idfVar.idfobjects["Controller:OutdoorAir".upper()]
    zoneToSys = associateZoneWithSys(idfVar)
    zoneNamesWithSys = zoneToSys.keys()
    zoneDone = {zn:False for zn in zoneNamesWithSys} #create a dictionary for each zone and whether it is part of a Controller:MechanicalVentilation
    for ctrlMechVent in ctrlMechVents:
        ctrlMechVent.System_Outdoor_Air_Method = methodOA
        ctrlMechVent.Demand_Controlled_Ventilation = 'Yes'
        #check off all the zones that are already used
        for fieldname in ctrlMechVent.fieldnames:
            possZoneName = ctrlMechVent[fieldname]
            if possZoneName in zoneNamesWithSys:
                zoneDone[possZoneName] = True
    airLoopHVACs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    sizingZones = idfVar.idfobjects['Sizing:Zone'.upper()]
    zoneNameToDsoaName = {sz.Zone_or_ZoneList_Name:sz.Design_Specification_Outdoor_Air_Object_Name for sz in sizingZones}
    for airLoopHVAC in airLoopHVACs:
        for ctrlOA in ctrlOAs:
            if ctrlOA.Return_Air_Node_Name == airLoopHVAC.Supply_Side_Inlet_Node_Name:
                if not ctrlOA.Mechanical_Ventilation_Controller_Name: #if blank add new Controller:MechanicalVentilation
                    if 'mechVent_' + ctrlOA.Name not in ctrlMechVentNms:
                        idfVar.newidfobject("Controller:MechanicalVentilation".upper())
                        ctrlMechVents[-1].Name = 'mechVent_' + ctrlOA.Name
                        ctrlMechVents[-1].Availability_Schedule_Name = 'qqAlways_1'
                        ctrlMechVents[-1].Demand_Controlled_Ventilation = 'Yes'
                        ctrlMechVents[-1].System_Outdoor_Air_Method = methodOA
                        ctrlMechVents[-1].Zone_Maximum_Outdoor_Air_Fraction = '1.0'
                        zonesInActiveSys = [k for (k,v) in zoneToSys.iteritems() if v == airLoopHVAC.Name]
                        for i,zone in enumerate(zonesInActiveSys,start=1):
                            ctrlMechVents[-1]['Zone_' + str(i) + '_Name'] = zone
                            ctrlMechVents[-1]['Design_Specification_Outdoor_Air_Object_Name_' + str(i)] = zoneNameToDsoaName[zone]
                            ctrlMechVents[-1]['Design_Specification_Zone_Air_Distribution_Object_Name_' + str(i)] = 'qqDesSpecZnAirDist10'

def areaInZone(idfVar):
    """
    Given an idf returns a dictionary of the area by name of zone
    """
    zones = idfVar.idfobjects['Zone'.upper()]
    zoneAreaPerZone = {}
    for zone in zones:
        zoneArea = modeleditor.zonearea(idfVar,zone.Name)
        zoneAreaPerZone[zone.Name] = zoneArea
    return zoneAreaPerZone

def peopleCountInZone(idfVar):
    """
    Given an idf returns a dictionary of the number of people by name of zone
    """
    zonePeopleCount = {}
    zones = idfVar.idfobjects['Zone'.upper()]
    peoples = idfVar.idfobjects['People'.upper()]
    for zone in zones:
        peopleCount = 0.0
        zoneArea = modeleditor.zonearea(idfVar,zone.Name)
        for people in peoples:
            if zone.Name == people.Zone_or_ZoneList_Name:
                if people.Number_of_People_Calculation_Method  == 'People':
                    try:
                        peopleCount = peopleCount + people.Number_of_People
                    except:
                        peopleCount = peopleCount + 0.0
                elif people.Number_of_People_Calculation_Method  == 'Area/Person':
                    try:
                        peopleCount = peopleCount + zoneArea / float(people.Zone_Floor_Area_per_Person)
                    except:
                        peopleCount = peopleCount + 0.0
                elif people.Number_of_People_Calculation_Method  == 'People/Area':
                    try:
                        peopleCount = peopleCount + zoneArea * float(people.People_per_Zone_Floor_Area)
                    except:
                        peopleCount = peopleCount + 0.0
        zonePeopleCount[zone.Name] = peopleCount
    return zonePeopleCount

def measHC11_VAVopt(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HC11','')
    adjustTransformerCapacity(theIdf,oldFileName)
# moved PoorEzHt baseline to be part of HC11_VAV since that is just one option in the VENT group of measures
# so the baseline was only being corrected by one of the possible three measures.
    modSizSysFor62rep(theIdf)
    modifyOrAddCtrMechVentPoorEzHt(theIdf)
    addGenericDSZADHt08(theIdf)
    makeDSZADpoorHeat(theIdf)
# end of what was part of PoorEzHt baseline.
    DSZADs = theIdf.idfobjects["DesignSpecification:ZoneAirDistribution".upper()]
    for DSZAD in DSZADs:
        DSZAD.Zone_Air_Distribution_Effectiveness_in_Cooling_Mode = 1.2
        DSZAD.Zone_Air_Distribution_Effectiveness_in_Heating_Mode = 1.0
        DSZAD.Zone_Secondary_Recirculation_Fraction = 0.0 # changed on April 6, 2015
    theIdf.saveas(newFileName)

def measHDE12_WtrAir(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HDE12',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    H2ODTstr, SupplyAirTempStr = optionCode.split('_')
    H2ODT = int(H2ODTstr)
    SupplyAirTemp = int(SupplyAirTempStr)
    chWsetPtLookup = {10:44, 12:43, 14:42, 15:42, 16:41, 18:40}
    chWsetPt = chWsetPtLookup[H2ODT]
    siH2ODT = round(H2ODT * 5. / 9., 1)
    siSupplyAirTemp = round((SupplyAirTemp - 32.0) * 5. / 9., 1)
    siChWsetPt = round((chWsetPt - 32.0) * 5. / 9., 1)
    newAirDeltaT = 24 - siSupplyAirTemp #the 24C was determined by looking at results of changes to the head and the engineering reference
    pumpExponent = 1.85
    fanExponent = 1.85
    sizingPlants = theIdf.idfobjects['Sizing:Plant'.upper()] #done
    sizingZones = theIdf.idfobjects['Sizing:Zone'.upper()] #done
    sizingSystems = theIdf.idfobjects['Sizing:System'.upper()] #done
    fanConstVols = theIdf.idfobjects['Fan:ConstantVolume'.upper()] #done
    fanVariVols = theIdf.idfobjects['Fan:VariableVolume'.upper()] #done
    coilHeatWaters = theIdf.idfobjects['Coil:Heating:Water'.upper()] #done
    pumpVariSpeeds = theIdf.idfobjects['Pump:VariableSpeed'.upper()] #done
    pumpConstSpeeds = theIdf.idfobjects['Pump:ConstantSpeed'.upper()] #done
    setptManOAResets = theIdf.idfobjects['SetpointManager:OutdoorAirReset'.upper()] #done
    setptManWarmestTFlows = theIdf.idfobjects['SetpointManager:WarmestTemperatureFlow'.upper()] #done
    controllerOAs = theIdf.idfobjects['Controller:OutdoorAir'.upper()] #done
    schdComps = theIdf.idfobjects['Schedule:Compact'.upper()]
    setptManSchds = theIdf.idfobjects['SetpointManager:Scheduled'.upper()]
    #Sizing:Plant
    origDeltaT = 5.56
    for sizingPlant in sizingPlants:
        if sizingPlant.Loop_Type == 'Cooling':
            origDeltaT = sizingPlant.Loop_Design_Temperature_Difference
            sizingPlant.Design_Loop_Exit_Temperature = siChWsetPt
            sizingPlant.Loop_Design_Temperature_Difference = siH2ODT
    #pumps - based on pumps with the word "cool" in the name
    pumpHeadMult = (origDeltaT / siH2ODT) ** pumpExponent
    #print "origDeltaT, newDeltaT, pumpHeadMult ", origDeltaT, siH2ODT, pumpHeadMult
    for pumpConstSpeed in pumpConstSpeeds:
        if 'cool' in pumpConstSpeed.Name.lower():
            pumpConstSpeed.Rated_Pump_Head = float(pumpConstSpeed.Rated_Pump_Head) * pumpHeadMult
    for pumpVariSpeed in pumpVariSpeeds:
        if 'cool' in pumpVariSpeed.Name.lower():
            pumpVariSpeed.Rated_Pump_Head = float(pumpVariSpeed.Rated_Pump_Head) * pumpHeadMult
    #Sizing:Zone
    origSATs = []
    for sizingZone in sizingZones:
        if sizingZone.Zone_Cooling_Design_Supply_Air_Temperature not in origSATs:
            origSATs.append(sizingZone.Zone_Cooling_Design_Supply_Air_Temperature)
        sizingZone.Zone_Cooling_Design_Supply_Air_Temperature = siSupplyAirTemp
    #fans
    origSATvals = [float(v) for v in origSATs]
    origAvgSAT = sum(origSATvals)/float(len(origSATvals))
    origAirDeltaT = 24 - origAvgSAT
    fanHeadMult = (origAirDeltaT / newAirDeltaT) ** fanExponent
    for fanConstVol in fanConstVols:
        fanConstVol.Pressure_Rise =  float(fanConstVol.Pressure_Rise) * fanHeadMult
    for fanVariVol in fanVariVols:
        fanVariVol.Pressure_Rise =  float(fanVariVol.Pressure_Rise) * fanHeadMult
    #Sizing:System
    for sizingSystem in sizingSystems:
        sizingSystem.Precool_Design_Temperature = siSupplyAirTemp
        sizingSystem.Central_Cooling_Design_Supply_Air_Temperature = siSupplyAirTemp
        if sizingSystem.Central_Heating_Design_Supply_Air_Temperature in origSATs:
            sizingSystem.Central_Heating_Design_Supply_Air_Temperature = siSupplyAirTemp
    #Coil:Heating:Water
    for coilHeatWater in coilHeatWaters:
        if coilHeatWater.Rated_Inlet_Air_Temperature in origSATs:
            coilHeatWater.Rated_Inlet_Air_Temperature = siSupplyAirTemp
    #SetpointManager:OutdoorAirReset
    for setptManOAReset in setptManOAResets:
        if float(setptManOAReset.Setpoint_at_Outdoor_High_Temperature) in origSATvals:
            setptManOAReset.Setpoint_at_Outdoor_High_Temperature = siSupplyAirTemp
    #SetpointManager:WarmestTemperatureFlow (only for school)
    for setptManWarmestTFlow in setptManWarmestTFlows:
        if float(setptManWarmestTFlow.Minimum_Setpoint_Temperature) in origSATvals:
            setptManWarmestTFlow.Minimum_Setpoint_Temperature = siSupplyAirTemp
    #Controller:OutdoorAir (only for large hotel)
    for controllerOA in controllerOAs:
        if controllerOA.Economizer_Minimum_Limit_Dry_Bulb_Temperature in origSATs:
            controllerOA.Economizer_Minimum_Limit_Dry_Bulb_Temperature = siSupplyAirTemp
    #Schedule:Compact
    # for any SetpointManager:Scheduled that references a schedule and that schedule has
    # either the water or air supply temperature change it to the new temperatures
    setPtSchdNames = [setPtMn.Schedule_Name for setPtMn in setptManSchds]
    for schdComp in schdComps:
        if schdComp.Name in setPtSchdNames:
            for fldNm in schdComp.fieldnames:
                if schdComp[fldNm] in origSATs:
                    schdComp[fldNm] = siSupplyAirTemp
                if schdComp[fldNm] == '6.7': #cannot find this value anywhere else
                    schdComp[fldNm] = siChWsetPt
    theIdf.saveas(newFileName)


def measHDO03_OccAHU(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HDO03',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    addThermoStatSetbackWhenEmpty(theIdf,bldgCode)
    modFanAndVAVWhenEmpty(theIdf,bldgCode)
    theIdf.saveas(newFileName)

def addThermoStatSetbackWhenEmpty(idfVar,bldgCode):
    peops = idfVar.idfobjects['People'.upper()]
    znCtrlThStats = idfVar.idfobjects['ZoneControl:Thermostat'.upper()]
    statDualStPts = idfVar.idfobjects['ThermostatSetpoint:DualSetpoint'.upper()]
    statSngHeatStPts = idfVar.idfobjects['ThermostatSetpoint:SingleHeating'.upper()]
    statSngCoolStPts = idfVar.idfobjects['ThermostatSetpoint:SingleCooling'.upper()]
    emsActus = idfVar.idfobjects['EnergyManagementSystem:Actuator'.upper()]
    # create a dicationary to look up the names to the objects
    statNameToObj = {}
    for statDualStPt in statDualStPts:
        statNameToObj[statDualStPt.Name] = statDualStPt
    for statSngHeatStPt in statSngHeatStPts:
        statNameToObj[statSngHeatStPt.Name] = statSngHeatStPt
    for statSngCoolStPt in statSngCoolStPts:
        statNameToObj[statSngCoolStPt.Name] = statSngCoolStPt
    filterKeyword = occuCntlZoneWords[bldgCode]
    countThStPtRefs = getCountThStPtRefs(idfVar)
    znNmToHeatSch = {}
    znNmToCoolSch = {}
    for peop in peops:
        curZnNameOrig = peop.Zone_or_ZoneList_Name
        curZnNameNoSpace = curZnNameOrig.replace(' ','_')
        curPeopNameOrig = peop.Name
        curPeopNameNoSpace = curPeopNameOrig.replace(' ','_')
        found = False
        coolStPtSchNms = []
        heatStPtSchNms = []
        if filterKeyword in curZnNameOrig:
            for znCtrlThStat in znCtrlThStats:
                if znCtrlThStat.Zone_or_ZoneList_Name == curZnNameOrig:
                    flds = znCtrlThStat.fieldnames
                    for fld  in flds:
                        if znCtrlThStat[fld] and 'Control' in fld and '_Name' in fld and 'Schedule' not in fld and 'Zone' not in fld:
                            curCtrlName = znCtrlThStat[fld]
                            statObj = statNameToObj[curCtrlName]
                            if statObj.key == 'ThermostatSetpoint:DualSetpoint':
                                if countThStPtRefs[curCtrlName] > 1:  #if referenced more than once, need to make a duplicate of it
                                    curCtrlObj = returnCopyOfObj(idfVar,statObj)
                                    curCtrlObj.Name = statObj.Name + '_' + curZnNameNoSpace
                                    znCtrlThStat[fld] = curCtrlObj.Name
                                    found = True
                                else:
                                    curCtrlObj = statObj
                                    found = True
                                origHeatNm =  curCtrlObj.Heating_Setpoint_Temperature_Schedule_Name
                                curCtrlObj.Heating_Setpoint_Temperature_Schedule_Name = origHeatNm.replace(' ','_') + '_' + curZnNameNoSpace
                                if [origHeatNm,curCtrlObj.Heating_Setpoint_Temperature_Schedule_Name] not in heatStPtSchNms:
                                    heatStPtSchNms.append([origHeatNm,curCtrlObj.Heating_Setpoint_Temperature_Schedule_Name])
                                origCoolNm = curCtrlObj.Cooling_Setpoint_Temperature_Schedule_Name
                                curCtrlObj.Cooling_Setpoint_Temperature_Schedule_Name = origCoolNm.replace(' ','_') + '_' + curZnNameNoSpace
                                if [origCoolNm,curCtrlObj.Cooling_Setpoint_Temperature_Schedule_Name] not in coolStPtSchNms:
                                    coolStPtSchNms.append([origCoolNm,curCtrlObj.Cooling_Setpoint_Temperature_Schedule_Name])
            znNmToHeatSch[curZnNameOrig] = heatStPtSchNms
            #print len(heatStPtSchNms),len(coolStPtSchNms)
            for heatStPtSchNm in heatStPtSchNms:
                oldName,newName = heatStPtSchNm
                oldSchObj = idfVar.getobject('Schedule:Compact'.upper(),oldName)
                newSchObj = returnCopyOfObj(idfVar,oldSchObj)
                oldSchObj.Name = newName
                idfVar.newidfobject('EnergyManagementSystem:Actuator'.upper())
                emsActus[-1].Name = newName + '_Override'
                emsActus[-1].Actuated_Component_Unique_Name = newName
                emsActus[-1].Actuated_Component_Type = 'Schedule:Compact'
                emsActus[-1].Actuated_Component_Control_Type = 'Schedule Value'
                lastHeatActuName = emsActus[-1].Name
            znNmToCoolSch[curZnNameOrig] = coolStPtSchNms
            for coolStPtSchNm in coolStPtSchNms:
                oldName,newName = coolStPtSchNm
                oldSchObj = idfVar.getobject('Schedule:Compact'.upper(),oldName)
                newSchObj = returnCopyOfObj(idfVar,oldSchObj)
                oldSchObj.Name = newName
                idfVar.newidfobject('EnergyManagementSystem:Actuator'.upper())
                emsActus[-1].Name = newName + '_Override'
                emsActus[-1].Actuated_Component_Unique_Name = newName
                emsActus[-1].Actuated_Component_Type = 'Schedule:Compact'
                emsActus[-1].Actuated_Component_Control_Type = 'Schedule Value'
                lastCoolActuName = emsActus[-1].Name
            unoccHeat,unoccCool = unoccupStPts[bldgCode]
            # EnergyManagementSystem:Program
            # Note: part of the program is duplicated here with the additional lines for the
            emsProg = idfVar.getobject('EnergyManagementSystem:Program'.upper(),curPeopNameNoSpace + '_emsProgAltPeop')
            old08 = emsProg.Program_Line_8
            old09 = emsProg.Program_Line_9
            old10 = emsProg.Program_Line_10
            emsProg.Program_Line_2  = '  ' + emsProg.Program_Line_2
            emsProg.Program_Line_3  = '  ' + emsProg.Program_Line_3
            emsProg.Program_Line_4  = '    SET ' + curPeopNameNoSpace + '_emsPeopleActuator = ' + curPeopNameNoSpace + '_emsDesignPeopleCount'
            emsProg.Program_Line_5  = '    SET ' + lastHeatActuName + ' = Null'  #this does not work right if multiple schedules but only one for reference buildings
            emsProg.Program_Line_6  = '    SET ' + lastCoolActuName + ' = Null'  #this does not work right if multiple schedules but only one for reference buildings
            emsProg.Program_Line_7  = '  ELSE'
            emsProg.Program_Line_8  = '    SET ' + curPeopNameNoSpace + '_emsPeopleActuator =  0.0 '
            emsProg.Program_Line_9  = '    SET ' + lastHeatActuName + ' = ' +  str(unoccHeat)
            emsProg.Program_Line_10 = '    SET ' + lastCoolActuName + ' = ' + str(unoccCool)
            emsProg.Program_Line_11 = '  ENDIF'
            emsProg.Program_Line_12 = old08
            emsProg.Program_Line_13 = '  ' + old09
            emsProg.Program_Line_14 = '  SET ' + lastHeatActuName + ' = Null'
            emsProg.Program_Line_15 = '  SET ' + lastCoolActuName + ' = Null'
            emsProg.Program_Line_16 = old10

def getCountThStPtRefs(idfVar):
    """ Return a dictionary of each ThermostSetpoint:* name and the number times it is referenced """
    zcStats = idfVar.idfobjects['ZoneControl:Thermostat'.upper()]
    statDuals = idfVar.idfobjects['ThermostatSetpoint:DualSetpoint'.upper()]
    statSngCls = idfVar.idfobjects['ThermostatSetpoint:SingleCooling'.upper()]
    statSngHts = idfVar.idfobjects['ThermostatSetpoint:SingleHeating'.upper()]
    cntRefs = {}
    for statDual in statDuals:
        cntRefs[statDual.Name] = 0
    for statSngCl in statSngCls:
        cntRefs[statSngCl.Name] = 0
    for statSngHt in statSngHts:
        cntRefs[statSngHt.Name] = 0
    for zcStat in zcStats:
        flds = zcStat.fieldnames
        for fld  in flds:
            if zcStat[fld] and 'Control' in fld and '_Name' in fld and 'Schedule' not in fld and 'Zone' not in fld:
                if zcStat[fld] in cntRefs:
                    cntRefs[zcStat[fld]] += 1
                else:
                    print "KEY NOT FOUND: ", zcStat[fld]
    #print cntRefs
    return cntRefs

def modFanAndVAVWhenEmpty(idfVar,bldgCode):
    peops = idfVar.idfobjects['People'.upper()]
    emsActus = idfVar.idfobjects['EnergyManagementSystem:Actuator'.upper()]
    zhvEqConns = idfVar.idfobjects['ZoneHVAC:EquipmentConnections'.upper()]
    znTozhvEqConns = {znec.Zone_Name:znec for znec in zhvEqConns}
    alhvUnHpW2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper()]
    znToAlhvUnHpW2As = {epObj.Controlling_Zone_or_Thermostat_Location:epObj for epObj in alhvUnHpW2As}
    alhvUnHpA2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    znToAlhvUnHpA2As = {epObj.Controlling_Zone_or_Thermostat_Location:epObj for epObj in alhvUnHpW2As}
    alhvUnHtCls = idfVar.idfobjects['AirLoopHVAC:Unitary:Furnace:HeatCool'.upper()]
    znToAlhvUnHtCls = {epObj.Controlling_Zone_or_Thermostat_Location:epObj for epObj in alhvUnHtCls}
    filterKeyword = occuCntlZoneWords[bldgCode]
    for peop in peops:
        curZnNameOrig = peop.Zone_or_ZoneList_Name
        curZnNameNoSpace = curZnNameOrig.replace(' ','_')
        curPeopNameOrig = peop.Name
        curPeopNameNoSpace = curPeopNameOrig.replace(' ','_')
        if filterKeyword in curZnNameOrig:
            eqLstName = znTozhvEqConns[curZnNameOrig].Zone_Conditioning_Equipment_List_Name
            curZhvEqList = idfVar.getobject('ZoneHVAC:EquipmentList'.upper(),eqLstName)
            newAvailName = ''
            oldAvailName = ''
            #print curZhvEqList
            if curZhvEqList.Zone_Equipment_1_Object_Type == 'ZoneHVAC:AirDistributionUnit':
                curZnEq1 = idfVar.getobject('ZoneHVAC:AirDistributionUnit'.upper(),curZhvEqList.Zone_Equipment_1_Name)
                # likely to be VAV
                # print curZnEq1
                if curZnEq1.Air_Terminal_Object_Type == 'AirTerminal:SingleDuct:VAV:Reheat':
                    curAtSdVAVrh = idfVar.getobject('AirTerminal:SingleDuct:VAV:Reheat'.upper(),curZnEq1.Air_Terminal_Name)
                    oldAvailName = curAtSdVAVrh.Availability_Schedule_Name
                    newAvailName = curZnNameNoSpace + '_VAV_AvailSch'
                    curAtSdVAVrh.Availability_Schedule_Name = newAvailName
                else:
                    print "AIR TERMINAL NOT SUPPORTED: ", curZnEq1.Air_Terminal_Object_Type
            elif curZhvEqList.Zone_Equipment_1_Object_Type == 'AirTerminal:SingleDuct:Uncontrolled':
                # print 'AirTerminal:SingleDuct:Uncontrolled: ' + curZhvEqList.Zone_Equipment_1_Name
                if curZnNameOrig in znToAlhvUnHpW2As: #water to air heat pump
                    curAlhvUnHpW2A = znToAlhvUnHpW2As[curZnNameOrig]
                    curSupFan = idfVar.getobject(curAlhvUnHpW2A.Supply_Air_Fan_Object_Type.upper(),curAlhvUnHpW2A.Supply_Air_Fan_Name)
                    oldAvailName = curSupFan.Availability_Schedule_Name
                    newAvailName = curZnNameNoSpace + '_Fan_AvailSch'
                    curSupFan.Availability_Schedule_Name = newAvailName
                elif curZnNameOrig in znToAlhvUnHtCls:  #AirLoopHVAC:Unitary:Furnace:HeatCool
                    curAlhvUnHtCls = znToAlhvUnHtCls[curZnNameOrig]
                    curSupFan = idfVar.getobject(curAlhvUnHtCls.Supply_Fan_Object_Type.upper(),curAlhvUnHtCls.Supply_Fan_Name)
                    oldAvailName = curSupFan.Availability_Schedule_Name
                    newAvailName = curZnNameNoSpace + '_Fan_AvailSch'
                    curSupFan.Availability_Schedule_Name = newAvailName
                elif curZnNameOrig in znToAlhvUnHpA2As:  #AirLoopHVAC:UnitaryHeatPump:AirToAir
                    curAlhvUnHpA2As = alhvUnHpA2As[curZnNameOrig]
                    curSupFan = idfVar.getobject(curAlhvUnHpA2As.Supply_Air_Fan_Object_Type.upper(),curAlhvUnHpA2As.Supply_Air_Fan_Name)
                    oldAvailName = curSupFan.Availability_Schedule_Name
                    newAvailName = curZnNameNoSpace + '_Fan_AvailSch'
                    curSupFan.Availability_Schedule_Name = newAvailName
            elif curZhvEqList.Zone_Equipment_2_Object_Type == 'ZoneHVAC:FourPipeFanCoil':
                zhFPFC = idfVar.getobject('ZoneHVAC:FourPipeFanCoil'.upper(),curZhvEqList.Zone_Equipment_1_Name)
                curSupFan = idfVar.getobject(zhFPFC.Supply_Air_Fan_Object_Type.upper(),zhFPFC.Supply_Air_Fan_Name)
                oldAvailName = curSupFan.Availability_Schedule_Name
                newAvailName = curZnNameNoSpace + '_Fan_AvailSch'
                curSupFan.Availability_Schedule_Name = newAvailName
                #  print 'ZoneHVAC:FourPipeFanCoil: ', curZhvEqList.Zone_Equipment_2_Name
            elif curZhvEqList.Zone_Equipment_2_Object_Type == 'ZoneHVAC:PackagedTerminalAirConditioner':
                zhPTAC = idfVar.getobject('ZoneHVAC:PackagedTerminalAirConditioner'.upper(),curZhvEqList.Zone_Equipment_1_Name)
                curSupFan = idfVar.getobject(zhPTAC.Supply_Air_Fan_Object_Type.upper(),zhPTAC.Supply_Air_Fan_Name)
                oldAvailName = curSupFan.Availability_Schedule_Name
                newAvailName = curZnNameNoSpace + '_Fan_AvailSch'
                curSupFan.Availability_Schedule_Name = newAvailName
                # print 'ZoneHVAC:PackagedTerminalAirConditioner: ', curZhvEqList.Zone_Equipment_2_Name
            else:
                print "ZONE EQUIPMENT NOT SUPPORTED: ", curZhvEqList.Zone_Equipment_1_Object_Type, curZhvEqList.Zone_Equipment_2_Object_Type

            if newAvailName:
                oldSchObj = idfVar.getobject('Schedule:Compact'.upper(),oldAvailName)
                newSchObj = returnCopyOfObj(idfVar,oldSchObj)
                newSchObj.Name = newAvailName
                idfVar.newidfobject('EnergyManagementSystem:Actuator'.upper())
                emsActus[-1].Name = newAvailName + '_Override'
                emsActus[-1].Actuated_Component_Unique_Name = newAvailName
                emsActus[-1].Actuated_Component_Type = 'Schedule:Compact'
                emsActus[-1].Actuated_Component_Control_Type = 'Schedule Value'
                emsProg = idfVar.getobject('EnergyManagementSystem:Program'.upper(),curPeopNameNoSpace + '_emsProgAltPeop')
                oldLine07  = emsProg.Program_Line_7  # '  ELSE'
                oldLine08  = emsProg.Program_Line_8  # '    SET ' + curPeopNameNoSpace + '_emsPeopleActuator =  0.0 '
                oldLine09  = emsProg.Program_Line_9  # '    SET ' + lastHeatActuName + ' = ' +  str(unoccHeat)
                oldLine10 = emsProg.Program_Line_10  # '    SET ' + lastCoolActuName + ' = ' + str(unoccCool)
                oldLine11 = emsProg.Program_Line_11  # '  ENDIF'
                oldLine12 = emsProg.Program_Line_12  # 'ELSE'
                oldLine13 = emsProg.Program_Line_13  # '  SET ' + curPeopNameNoSpace + '_emsPeopleActuator =  Null '
                oldLine14 = emsProg.Program_Line_14  # '  SET HtgSetP_Sch_Perimeter_top_ZN_1_Override = Null,
                oldLine15 = emsProg.Program_Line_15  # '  SET ClgSetP_Sch_Perimeter_top_ZN_1_Override = Null,
                oldLine16 = emsProg.Program_Line_16  # 'ENDIF;
                emsProg.Program_Line_7  = '    SET ' + newAvailName + '_Override = 1.0 '
                emsProg.Program_Line_8  = oldLine07
                emsProg.Program_Line_9  = oldLine08
                emsProg.Program_Line_10  = oldLine09
                emsProg.Program_Line_11 = oldLine10
                emsProg.Program_Line_12 = '    SET ' + newAvailName + '_Override = 0.0 '
                emsProg.Program_Line_13 = oldLine11
                emsProg.Program_Line_14 = '  IF (' + peops[0].Number_of_People_Schedule_Name + '_emsOrigPeopSch == 0.0)'
                emsProg.Program_Line_15 = '    SET ' + newAvailName + '_Override = 1.0 '
                emsProg.Program_Line_16 = '  ENDIF'
                emsProg.Program_Line_17 = oldLine12
                emsProg.Program_Line_18 = oldLine13
                emsProg.Program_Line_19 = oldLine14
                emsProg.Program_Line_20 = oldLine15
                emsProg.Program_Line_21 = '  SET ' + newAvailName + '_Override = 1.0 '
                emsProg.Program_Line_22 = oldLine16

def measHV09_ERV(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HV09','')
    adjustTransformerCapacity(theIdf,oldFileName)
    addHXifNotPresent(theIdf)
    impEffHx(theIdf)
    theIdf.saveas(newFileName)

def addHXifNotPresent(idfVar):
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    stPtMnMxAirs = idfVar.idfobjects["SetpointManager:MixedAir".upper()]
    stPtNdToStPtMnMxAir = {s.Setpoint_Node_or_NodeList_Name:s for s in stPtMnMxAirs}
    znHvEqCns = idfVar.idfobjects["ZoneHVAC:EquipmentConnections".upper()]
    fanCVs = idfVar.idfobjects["Fan:ConstantVolume".upper()]
    nmToZnHvEqCns = {s.Zone_Name:s for s in znHvEqCns}
    zoneToSys = associateZoneWithSys(idfVar)
    for airLoopHVAC in airLoopHVACs:
        curBranchList = idfVar.getobject('BranchList'.upper(),airLoopHVAC.Branch_List_Name)
        curBranch = idfVar.getobject('Branch'.upper(),curBranchList.Branch_1_Name)
        curFan = getFanForBranch(idfVar,curBranch)
        #print curFan
        if curBranch.Component_1_Object_Type == 'AirLoopHVAC:OutdoorAirSystem':
            curOAsys = idfVar.getobject('AirLoopHVAC:OutdoorAirSystem'.upper(),curBranch.Component_1_Name)
            curOAsysEqp = idfVar.getobject('AirLoopHVAC:OutdoorAirSystem:EquipmentList'.upper(),curOAsys.Outdoor_Air_Equipment_List_Name)
            curCtrlLst = idfVar.getobject('AirLoopHVAC:ControllerList'.upper(),curOAsys.Controller_List_Name)
            addStPtMnSzRh = False
            if curCtrlLst.Controller_1_Object_Type == 'Controller:OutdoorAir':
                curCntrlOA = idfVar.getobject('Controller:OutdoorAir'.upper(),curCtrlLst.Controller_1_Name)
                #print airLoopHVAC.Name
                #print curCntrlOA
                if curCntrlOA.Mixed_Air_Node_Name not in stPtNdToStPtMnMxAir:
                    addStPtMnSzRh = True
                #    print 'SetpointManager:MixedAir not found using: ', curCntrlOA.Mixed_Air_Node_Name
                #else:
                #    curStPtMnMxAir = stPtNdToStPtMnMxAir[curCntrlOA.Mixed_Air_Node_Name]
                #    print 'SetpointManager:MixedAir: ', curStPtMnMxAir.Name
            else:
                print "First item in AirLoopHVAC:ControllerList not Controller:OutdoorAir as expected"
                print curCtrlLst
            if curOAsysEqp.Component_1_Object_Type != 'HeatExchanger:AirToAir:SensibleAndLatent':
                if curOAsysEqp.Component_1_Object_Type == 'OutdoorAir:Mixer':
                    curOAmix = idfVar.getobject('OutdoorAir:Mixer'.upper(),curOAsysEqp.Component_1_Name)
                else:
                    print "First item in AirLoopHVAC:EquipmentList not OutdoorAir:Mixer as expected"
                    print curOAsysEqp
                # move the first component to the second position - no second component is expected
                if not curOAsysEqp.Component_2_Object_Type:
                    curOAsysEqp.Component_2_Object_Type = curOAsysEqp.Component_1_Object_Type
                    curOAsysEqp.Component_2_Name = curOAsysEqp.Component_1_Name
                    # add a heat exchanger
                    curOAsysEqp.Component_1_Object_Type = 'HeatExchanger:AirToAir:SensibleAndLatent'
                    curOAsysEqp.Component_1_Name = airLoopHVAC.Name + '_HeatRecHX'
                    curHxA2A = idfVar.newidfobject("HeatExchanger:AirToAir:SensibleAndLatent".upper())
                    curHxA2A.Name = airLoopHVAC.Name + '_HeatRecHX'
                    curHxA2A.Availability_Schedule_Name = 'qqAlwaysOn'
                    curHxA2A.Nominal_Supply_Air_Flow_Rate = 'autosize'
                    #define the effectiveness in impEffHx function
                    curHxA2A.Supply_Air_Inlet_Node_Name = curCntrlOA.Actuator_Node_Name
                    curHxA2A.Supply_Air_Outlet_Node_Name = airLoopHVAC.Name + '_HeatRecHX_OutletNd'
                    curHxA2A.Exhaust_Air_Inlet_Node_Name = curCntrlOA.Relief_Air_Outlet_Node_Name
                    curHxA2A.Exhaust_Air_Outlet_Node_Name = airLoopHVAC.Name + '_HeatRecHX_SecondOutletNd'
                    curHxA2A.Nominal_Electric_Power = 100 # need to find a better value for this
                    curHxA2A.Supply_Air_Outlet_Temperature_Control = 'Yes'
                    curHxA2A.Heat_Exchanger_Type = 'Rotary'
                    curHxA2A.Frost_Control_Type = 'ExhaustOnly'
                    curHxA2A.Threshold_Temperature = -23.3
                    curHxA2A.Initial_Defrost_Time_Fraction = 0.167
                    curHxA2A.Rate_of_Defrost_Time_Fraction_Increase = 1.44
                    curHxA2A.Economizer_Lockout = 'No'
                    # fix if exhuast fan exists - March 5, 2015
                    for fanCV in fanCVs:
                        if fanCV.Air_Inlet_Node_Name == curHxA2A.Exhaust_Air_Inlet_Node_Name:
                            curHxA2A.Exhaust_Air_Inlet_Node_Name = fanCV.Air_Outlet_Node_Name
                    # add SetpointManager:OutdoorAirPretreat
                    curStPtMnOaPre = idfVar.newidfobject("SetpointManager:OutdoorAirPretreat".upper())
                    curStPtMnOaPre.Name = airLoopHVAC.Name + '_HxSupplyAirTempMngr'
                    curStPtMnOaPre.Control_Variable = 'Temperature'
                    curStPtMnOaPre.Minimum_Setpoint_Temperature = -99
                    curStPtMnOaPre.Maximum_Setpoint_Temperature = 99
                    curStPtMnOaPre.Minimum_Setpoint_Humidity_Ratio = 0.000001
                    curStPtMnOaPre.Maximum_Setpoint_Humidity_Ratio = 1.0
                    curStPtMnOaPre.Reference_Setpoint_Node_Name = curBranch.Component_1_Outlet_Node_Name
                    curStPtMnOaPre.Mixed_Air_Stream_Node_Name = curBranch.Component_1_Outlet_Node_Name
                    curStPtMnOaPre.Outdoor_Air_Stream_Node_Name = curCntrlOA.Actuator_Node_Name
                    curStPtMnOaPre.Return_Air_Stream_Node_Name = curCntrlOA.Return_Air_Node_Name
                    curStPtMnOaPre.Setpoint_Node_or_NodeList_Name = airLoopHVAC.Name + '_HeatRecHX_OutletNd'
                    # change one node in the OutdoorAir:Mixer
                    curOAmix.Outdoor_Air_Stream_Node_Name = airLoopHVAC.Name + '_HeatRecHX_OutletNd'
                    # add SetpointManager:SingleZone:Reheat
                    if addStPtMnSzRh:
                        curStPtMnSzRh = idfVar.newidfobject("SetpointManager:SingleZone:Reheat".upper())
                        curZoneName = ''
                        for k,v in zoneToSys.items():
                            if v == airLoopHVAC.Name:
                                curZoneName = k
                                exit
                        #print airLoopHVAC.Name, curZoneName
                        curZnHvEqCn = nmToZnHvEqCns[curZoneName]
                        curStPtMnSzRh.Name = airLoopHVAC.Name + '_StPtMnSzRh'
                        curStPtMnSzRh.Control_Variable = 'Temperature'
                        curStPtMnSzRh.Minimum_Supply_Air_Temperature = 13
                        curStPtMnSzRh.Maximum_Supply_Air_Temperature = 45
                        curStPtMnSzRh.Control_Zone_Name = curZoneName
                        curStPtMnSzRh.Zone_Node_Name = curZnHvEqCn.Zone_Air_Node_Name
                        curStPtMnSzRh.Zone_Inlet_Node_Name = curZnHvEqCn.Zone_Air_Inlet_Node_or_NodeList_Name
                        curStPtMnSzRh.Setpoint_Node_or_NodeList_Name = curBranch.Component_1_Outlet_Node_Name
                    # for new system just add 0.5" to the pressure faced by the fan and increase its efficiency
                    curFan.Pressure_Rise = float(curFan.Pressure_Rise) + 125
                    if curFan.Fan_Total_Efficiency < 0.75:
                        curFan.Fan_Total_Efficiency = 0.75
                else:
                    print "Found second component on AirLoopHVAC:OutdoorAirSystem:EquipmentList which was not expected"
            else:
                # for existing system just increase fan efficiency
                if curFan.Fan_Total_Efficiency < 0.75:
                    curFan.Fan_Total_Efficiency = 0.75
                #curHxA2A = idfVar.getobject('HeatExchanger:AirToAir:SensibleAndLatent'.upper(),curOAsysEqp.Component_1_Name)
                #print airLoopHVAC.Name, curHxA2A.Nominal_Electric_Power
        else:
            print 'branch does not start with AirLoopHVAC:OutdoorAirSystem'
            print  curBranch
    alwaysOneSchObj = idfVar.newidfobject("Schedule:Compact".upper())
    alwaysOneSchObj.Name = "qqAlwaysOn"
    alwaysOneSchObj.Schedule_Type_Limits_Name = "Any Number"
    alwaysOneSchObj.Field_1 = "Through: 12/31"
    alwaysOneSchObj.Field_2 = "For: AllDays"
    alwaysOneSchObj.Field_3 = "Until: 24:00"
    alwaysOneSchObj.Field_4 = "1.0"

def impEffHx(idfVar):
    HXs = idfVar.idfobjects["HeatExchanger:AirToAir:SensibleAndLatent".upper()]
    for HX in HXs:
        HX.Sensible_Effectiveness_at_100_Heating_Air_Flow = 0.80
        HX.Latent_Effectiveness_at_100_Heating_Air_Flow = 0.78
        HX.Sensible_Effectiveness_at_75_Heating_Air_Flow = 0.84
        HX.Latent_Effectiveness_at_75_Heating_Air_Flow = 0.81
        HX.Sensible_Effectiveness_at_100_Cooling_Air_Flow = 0.80
        HX.Latent_Effectiveness_at_100_Cooling_Air_Flow = 0.74
        HX.Sensible_Effectiveness_at_75_Cooling_Air_Flow = 0.84
        HX.Latent_Effectiveness_at_75_Cooling_Air_Flow = 0.82

def getFanForBranch(idfVar,curMainBrnch):
    alUnitHpW2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper()]
    alUnitHpW2Anms = [u.Name for u in alUnitHpW2As]
    alUnitFurnHCs = idfVar.idfobjects['AirLoopHVAC:Unitary:Furnace:HeatCool'.upper()]
    alUnitFurnHCnms = [u.Name for u in alUnitFurnHCs]
    alUnitHCs = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatCool'.upper()]
    alUnitHCnms = [u.Name for u in alUnitHCs]
    alUnitHpA2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    alUnitHpA2Anms = [u.Name for u in alUnitHpA2As]
    fanVarVols = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    fanVarVolNms = [u.Name for u in fanVarVols]
    fanConstVols = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    fanConstVolNms = [u.Name for u in fanConstVols]
    flds = curMainBrnch.fieldnames
    for fld  in flds:
        if curMainBrnch[fld] and 'Component' in fld and '_Name' in fld and 'Inlet' not in fld and 'Outlet' not in fld:
            if curMainBrnch[fld] in alUnitHpW2Anms:
                curUnitObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper(),curMainBrnch[fld])
                curFanObj = idfVar.getobject(curUnitObj.Supply_Air_Fan_Object_Type.upper(),curUnitObj.Supply_Air_Fan_Name)
            elif curMainBrnch[fld] in alUnitFurnHCnms:
                curUnitObj = idfVar.getobject('AirLoopHVAC:Unitary:Furnace:HeatCool'.upper(),curMainBrnch[fld])
                curFanObj = idfVar.getobject(curUnitObj.Supply_Fan_Object_Type.upper(),curUnitObj.Supply_Fan_Name)
            elif curMainBrnch[fld] in alUnitHCnms:
                curUnitObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatCool'.upper(),curMainBrnch[fld])
                curFanObj = idfVar.getobject(curUnitObj.Supply_Fan_Object_Type.upper(),curUnitObj.Supply_Fan_Name)
            elif curMainBrnch[fld] in alUnitHpA2Anms:
                curUnitObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper(),curMainBrnch[fld])
                curFanObj = idfVar.getobject(curUnitObj.Supply_Air_Fan_Object_Type.upper(),curUnitObj.Supply_Air_Fan_Name)
            elif curMainBrnch[fld] in fanVarVolNms:
                curFanObj = idfVar.getobject('Fan:VariableVolume'.upper(),curMainBrnch[fld])
            elif curMainBrnch[fld] in fanConstVolNms:
                curFanObj = idfVar.getobject('Fan:ConstantVolume'.upper(),curMainBrnch[fld])
    return curFanObj

def measHCE16_DXcool(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HCE16','')
    adjustTransformerCapacity(theIdf,oldFileName)
    fanEffFactor =  1.12
    OrigCOPtoEquipClass = {3.299403351: "ExtmLrg760",
                           3.29940335082: "ExtmLrg760",
                           3.399288815: "VeryLrg240to760",
                           3.39928881549: "VeryLrg240to760",
                           3.73: "PTAC",
                           3.81: "PTAC", #90.1-2013
                           3.732240364: "Lrg135to240",
                           3.73224036438: "Lrg135to240",
                           3.798830674: "Med65to135",
                           3.79883067416: "Med65to135",
                           3.911568069: "Sml65",
                           3.91156806861: "Sml65",
                           4.1171323549: "Sml65"  #90.1-2013
                           }

    changeToUnitarySystem(theIdf)
    coilDX1s = theIdf.idfobjects["Coil:Cooling:DX:SingleSpeed".upper()]
    coilDX2s = theIdf.idfobjects["Coil:Cooling:DX:TwoSpeed".upper()]
    fanVaris = theIdf.idfobjects["Fan:VariableVolume".upper()]
    PTACs = theIdf.idfobjects["ZoneHVAC:PackagedTerminalAirConditioner".upper()]
    PTACnames = [p.Cooling_Coil_Name for p in PTACs]
    coilSysDXs =  theIdf.idfobjects["CoilSystem:Cooling:DX".upper()]
    unitarySystems = theIdf.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    # for the single speed DX coils delete each and use a two speed coil instead
    addCurves = False
    for coilDX1 in coilDX1s:
        if coilDX1.Name not in PTACnames:
            theIdf.newidfobject('Coil:Cooling:DX:TwoSpeed'.upper())
            coilDX2s[-1].Name = coilDX1.Name
            coilDX2s[-1].Availability_Schedule_Name = coilDX1.Availability_Schedule_Name
            coilDX2s[-1].High_Speed_Gross_Rated_Total_Cooling_Capacity = coilDX1.Gross_Rated_Total_Cooling_Capacity
            coilDX2s[-1].High_Speed_Rated_Sensible_Heat_Ratio = coilDX1.Gross_Rated_Sensible_Heat_Ratio
            coilDX2s[-1].High_Speed_Rated_Air_Flow_Rate = coilDX1.Rated_Air_Flow_Rate
            coilDX2s[-1].High_Speed_Gross_Rated_Cooling_COP = coilDX1.Gross_Rated_Cooling_COP
            coilDX2s[-1].Unit_Internal_Static_Air_Pressure = coilDX1.Name
            coilDX2s[-1].Air_Inlet_Node_Name = coilDX1.Air_Inlet_Node_Name
            coilDX2s[-1].Air_Outlet_Node_Name = coilDX1.Air_Outlet_Node_Name
            coilDX2s[-1].Total_Cooling_Capacity_Function_of_Temperature_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_CapFT'
            coilDX2s[-1].Total_Cooling_Capacity_Function_of_Flow_Fraction_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_CapFF'
            coilDX2s[-1].Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
            coilDX2s[-1].Energy_Input_Ratio_Function_of_Flow_Fraction_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_EIRFFF'
            coilDX2s[-1].Part_Load_Fraction_Correlation_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_PLR'
            coilDX2s[-1].Low_Speed_Gross_Rated_Total_Cooling_Capacity = "AUTOSIZE"
            coilDX2s[-1].Low_Speed_Gross_Rated_Sensible_Heat_Ratio = "AUTOSIZE"
            coilDX2s[-1].Low_Speed_Rated_Air_Flow_Rate = "AUTOSIZE"
            coilDX2s[-1].Low_Speed_Total_Cooling_Capacity_Function_of_Temperature_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_CapFT'
            coilDX2s[-1].Low_Speed_Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
            addCurves = True
            #change the reference in CoilSystem:Cooling:DX
            for coilSysDX in coilSysDXs:
                if coilSysDX.Cooling_Coil_Name == coilDX1.Name:
                    coilSysDX.Cooling_Coil_Object_Type = 'Coil:Cooling:DX:TwoSpeed'
            #change the reference in AirLoopHVAC:UnitarySystem (which had been other system types previously)
            for unitarySystem in unitarySystems:
                if unitarySystem.Cooling_Coil_Name == coilDX1.Name:
                    unitarySystem.Cooling_Coil_Object_Type = 'Coil:Cooling:DX:TwoSpeed'
            #finally get rid of Coil:Cooling:DX:SingleSpeed
            theIdf.removeidfobject(coilDX1)
        else: #for PTACs just change the nominal COP
            coilDX1.Gross_Rated_Cooling_COP =  4.89

    if addCurves:
        capFT = theIdf.newidfobject('Curve:Biquadratic'.upper())
        capFT.Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_CapFT'
        capFT.Coefficient1_Constant = 0.42415
        capFT.Coefficient2_x =        0.04426
        capFT.Coefficient3_x2 =      -0.00042
        capFT.Coefficient4_y =        0.00333
        capFT.Coefficient5_y2 =      -8e-05
        capFT.Coefficient6_xy =      -0.00021
        capFT.Minimum_Value_of_x =    2.0
        capFT.Maximum_Value_of_x =    30.0
        capFT.Minimum_Value_of_y =    10.0
        capFT.Maximum_Value_of_y =    65.0

        capFFF = theIdf.newidfobject('Curve:Quadratic'.upper())
        capFFF.Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_CapFF'
        capFFF.Coefficient1_Constant = 0.77136
        capFFF.Coefficient2_x =        0.34053
        capFFF.Coefficient3_x2 =      -0.11088
        capFFF.Minimum_Value_of_x =    0.75918
        capFFF.Maximum_Value_of_x =    1.13877

        eirFT = theIdf.newidfobject('Curve:Biquadratic'.upper())
        eirFT.Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
        eirFT.Coefficient1_Constant = 1.23649
        eirFT.Coefficient2_x =       -0.02431
        eirFT.Coefficient3_x2 =       0.00057
        eirFT.Coefficient4_y =       -0.01434
        eirFT.Coefficient5_y2 =       0.00063
        eirFT.Coefficient6_xy =      -0.00038
        eirFT.Minimum_Value_of_x =    2.0
        eirFT.Maximum_Value_of_x =    30.0
        eirFT.Minimum_Value_of_y =    10.0
        eirFT.Maximum_Value_of_y =    65.0

        eirFFF = theIdf.newidfobject('Curve:Quadratic'.upper())
        eirFFF.Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_EIRFFF'
        eirFFF.Coefficient1_Constant = 1.2055
        eirFFF.Coefficient2_x =       -0.32953
        eirFFF.Coefficient3_x2 =       0.12308
        eirFFF.Minimum_Value_of_x =    0.75918
        eirFFF.Maximum_Value_of_x =    1.13877

        fPLR = theIdf.newidfobject('Curve:Quadratic'.upper())
        fPLR.Name = 'qq2CoolCLennoxStandard10Ton_TGA120S2B_PLR'
        fPLR.Coefficient1_Constant = 0.771
        fPLR.Coefficient2_x =        0.229
        fPLR.Coefficient3_x2 =       0.0
        fPLR.Minimum_Value_of_x =    0.0
        fPLR.Maximum_Value_of_x =    1.0

    # for the two speed DX coils just replace the COPs
    for coilDX2 in coilDX2s:
        HiCOP = coilDX2.High_Speed_Gross_Rated_Cooling_COP
        if HiCOP not in OrigCOPtoEquipClass.keys():
            print "Did not find ", HiCOP, newFileName, coilDX2.Name
        equipClass = OrigCOPtoEquipClass[HiCOP]
        intStatic,newHiCOP,newLowCOP = getClassTypeToCOPs(equipClass,coilDX2) # was intStatic,newHiCOP,newLowCOP = classTypeToCOPs[(equipClass,curveType)]
        coilDX2.High_Speed_Gross_Rated_Cooling_COP = newHiCOP
        coilDX2.Low_Speed_Gross_Rated_Cooling_COP = newLowCOP
        coilDX2.Unit_Internal_Static_Air_Pressure = intStatic
        #now convert the referenced fans
        branchWithDX = findBranchWithNode(theIdf,coilDX2.Air_Inlet_Node_Name)
        #print "branch name for node: ", coilDX2.Air_Inlet_Node_Name, " -- ", branchWithDX
        fanWithDX = findComponentOnBranch(theIdf,"Fan:VariableVolume",branchWithDX)
        #print "  fan name: ",fanWithDX
        for fanVari in fanVaris:
            if fanVari.Name == fanWithDX:
                fanVari.Fan_Total_Efficiency = fanVari.Fan_Total_Efficiency * fanEffFactor
    theIdf.saveas(newFileName)

def getClassTypeToCOPs(equipClass,curCoilDX2):
    classTypeToCOPs = {
                       ("PTAC","Carrier"):(235,4.89,8.27),
                       ("Sml65","Carrier"):(220,5.03,8.49),
                       ("Med65to135","Carrier"):(227,4.97,8.415),
                       ("Lrg135to240","Carrier"):(235,4.89,8.27),
                       ("VeryLrg240to760","Carrier"):(275,4.47,7.577),
                       ("ExtmLrg760","Carrier"):(283,4.34,7.36),
                       ("PTAC","Lennox"):(221,4.89,13.54),
                       ("Sml65","Lennox"):(207,5.03,13.75),
                       ("Med65to135","Lennox"):(212,4.97,13.67),
                       ("Lrg135to240","Lennox"):(221,4.89,13.54),
                       ("VeryLrg240to760","Lennox"):(266,4.47,12.82),
                       ("ExtmLrg760","Lennox"):(274,4.34,12.44),
                       ("PTAC","Unitary"):(149,4.89,11.57),
                       ("Sml65","Unitary"):(138,5.03,11.79),
                       ("Med65to135","Unitary"):(143,4.97,11.73),
                       ("Lrg135to240","Unitary"):(149,4.89,11.57),
                       ("VeryLrg240to760","Unitary"):(185,4.47,10.84),
                       ("ExtmLrg760","Unitary"):(193,4.34,10.57),
                       }
    TCapFTemp = curCoilDX2.Total_Cooling_Capacity_Function_of_Temperature_Curve_Name
    #print "TCapFTemp: ",TCapFTemp,newFileName
    if "Carrier" in TCapFTemp:
        curveType = "Carrier"
    elif "Lennox" in  TCapFTemp:
        curveType = "Lennox"
    elif "Standard" in  TCapFTemp:
        curveType = "Lennox"
    elif "Unitary" in  TCapFTemp:
        curveType = "Unitary"
    else:
        print "  **No curveType found: ", TCapFTemp
        curveType = "Lennox" #default value
    intStatic,newHiCOP,newLowCOP = classTypeToCOPs[(equipClass,curveType)]
    return intStatic,newHiCOP,newLowCOP

def changeToUnitarySystem(idfVar):
    bldgs = idfVar.idfobjects['Building'.upper()]
    unitFurnHCs = idfVar.idfobjects['AirLoopHVAC:Unitary:Furnace:HeatCool'.upper()]
    unitHCs = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatCool'.upper()]
    unitHPA2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    unitarySystems = idfVar.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    branches = idfVar.idfobjects["Branch".upper()]
    #first change all the branches that reference the old systems to UnitarySystem
    for branch in branches:
        for fld in branch.fieldnames:
            if branch[fld] == 'AirLoopHVAC:Unitary:Furnace:HeatCool':
                branch[fld] = 'AirLoopHVAC:UnitarySystem'
            if branch[fld] == 'AirLoopHVAC:UnitaryHeatCool':
                branch[fld] = 'AirLoopHVAC:UnitarySystem'
            if branch[fld] == 'AirLoopHVAC:UnitaryHeatPump:AirToAir':
                branch[fld] = 'AirLoopHVAC:UnitarySystem'
    for unitFurnHC in unitFurnHCs:
        makeHeatCoolIntoUnitarySystem(idfVar,unitFurnHC)
    unitFurnHCs[:] = []  #deletes all items in the list
    for unitHC in unitHCs:
        makeHeatCoolIntoUnitarySystem(idfVar,unitHC)
    unitHCs[:] = []
    for unitHPA2A in unitHPA2As:
        makeHeatPumpIntoUnitarySystem(idfVar,unitHPA2A)
    unitHPA2As[:] = []

def makeHeatPumpIntoUnitarySystem(idfVar,oldSys):
    idfVar.newidfobject('AirLoopHVAC:UnitarySystem'.upper())
    #print "  ",oldSys.Name
    unitarySystems = idfVar.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    unitarySystems[-1].Name = oldSys.Name
    unitarySystems[-1].Control_Type = 'Load'
    unitarySystems[-1].Controlling_Zone_or_Thermostat_Location = oldSys.Controlling_Zone_or_Thermostat_Location
    unitarySystems[-1].Dehumidification_Control_Type = 'None'
    unitarySystems[-1].Availability_Schedule_Name = oldSys.Availability_Schedule_Name
    unitarySystems[-1].Air_Inlet_Node_Name = oldSys.Air_Inlet_Node_Name
    unitarySystems[-1].Air_Outlet_Node_Name = oldSys.Air_Outlet_Node_Name
    unitarySystems[-1].Supply_Fan_Object_Type = oldSys.Supply_Air_Fan_Object_Type
    unitarySystems[-1].Supply_Fan_Name = oldSys.Supply_Air_Fan_Name
    unitarySystems[-1].Fan_Placement = oldSys.Fan_Placement
    unitarySystems[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name = oldSys.Supply_Air_Fan_Operating_Mode_Schedule_Name
    unitarySystems[-1].Heating_Coil_Object_Type = oldSys.Heating_Coil_Object_Type
    unitarySystems[-1].Heating_Coil_Name = oldSys.Heating_Coil_Name
    unitarySystems[-1].Cooling_Coil_Object_Type = oldSys.Cooling_Coil_Object_Type
    unitarySystems[-1].Cooling_Coil_Name = oldSys.Cooling_Coil_Name
    unitarySystems[-1].Supplemental_Heating_Coil_Object_Type = oldSys.Supplemental_Heating_Coil_Object_Type
    unitarySystems[-1].Supplemental_Heating_Coil_Name = oldSys.Supplemental_Heating_Coil_Name
    unitarySystems[-1].Cooling_Supply_Air_Flow_Rate_Method = 'SupplyAirFlowRate'
    unitarySystems[-1].Cooling_Supply_Air_Flow_Rate = oldSys.Cooling_Supply_Air_Flow_Rate
    unitarySystems[-1].Heating_Supply_Air_Flow_Rate_Method = 'SupplyAirFlowRate'
    unitarySystems[-1].Heating_Supply_Air_Flow_Rate = oldSys.Heating_Supply_Air_Flow_Rate
    unitarySystems[-1].No_Load_Supply_Air_Flow_Rate_Method = 'SupplyAirFlowRate'
    unitarySystems[-1].No_Load_Supply_Air_Flow_Rate = oldSys.No_Load_Supply_Air_Flow_Rate
    unitarySystems[-1].Maximum_Supply_Air_Temperature = oldSys.Maximum_Supply_Air_Temperature_from_Supplemental_Heater

def makeHeatCoolIntoUnitarySystem(idfVar,oldSys):
    idfVar.newidfobject('AirLoopHVAC:UnitarySystem'.upper())
    #print "  ",oldSys.Name
    existingFieldNames = oldSys.fieldnames
    unitarySystems = idfVar.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    unitarySystems[-1].Name = oldSys.Name
    unitarySystems[-1].Control_Type = 'Load'
    unitarySystems[-1].Controlling_Zone_or_Thermostat_Location = oldSys.Controlling_Zone_or_Thermostat_Location
    unitarySystems[-1].Dehumidification_Control_Type = 'None'
    unitarySystems[-1].Availability_Schedule_Name = oldSys.Availability_Schedule_Name
    if 'Furnace_Air_Inlet_Node_Name' in existingFieldNames:
        unitarySystems[-1].Air_Inlet_Node_Name = oldSys.Furnace_Air_Inlet_Node_Name
        unitarySystems[-1].Air_Outlet_Node_Name = oldSys.Furnace_Air_Outlet_Node_Name
    else:
        unitarySystems[-1].Air_Inlet_Node_Name = oldSys.Unitary_System_Air_Inlet_Node_Name
        unitarySystems[-1].Air_Outlet_Node_Name = oldSys.Unitary_System_Air_Outlet_Node_Name
    unitarySystems[-1].Supply_Fan_Object_Type = oldSys.Supply_Fan_Object_Type
    unitarySystems[-1].Supply_Fan_Name = oldSys.Supply_Fan_Name
    unitarySystems[-1].Fan_Placement = oldSys.Fan_Placement
    unitarySystems[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name = oldSys.Supply_Air_Fan_Operating_Mode_Schedule_Name
    unitarySystems[-1].Heating_Coil_Object_Type = oldSys.Heating_Coil_Object_Type
    unitarySystems[-1].Heating_Coil_Name = oldSys.Heating_Coil_Name
    unitarySystems[-1].Cooling_Coil_Object_Type = oldSys.Cooling_Coil_Object_Type
    unitarySystems[-1].Cooling_Coil_Name = oldSys.Cooling_Coil_Name
    unitarySystems[-1].Cooling_Supply_Air_Flow_Rate_Method = 'SupplyAirFlowRate'
    unitarySystems[-1].Cooling_Supply_Air_Flow_Rate = oldSys.Cooling_Supply_Air_Flow_Rate
    unitarySystems[-1].Heating_Supply_Air_Flow_Rate_Method = 'SupplyAirFlowRate'
    unitarySystems[-1].Heating_Supply_Air_Flow_Rate = oldSys.Heating_Supply_Air_Flow_Rate
    unitarySystems[-1].No_Load_Supply_Air_Flow_Rate_Method = 'SupplyAirFlowRate'
    unitarySystems[-1].No_Load_Supply_Air_Flow_Rate = oldSys.No_Load_Supply_Air_Flow_Rate
    unitarySystems[-1].Maximum_Supply_Air_Temperature = oldSys.Maximum_Supply_Air_Temperature

def findBranchWithNode(idfVar,nameOfNode):
    branches = idfVar.idfobjects["Branch".upper()]
    for branch in branches:
        for fld in branch.fieldnames:
            if "node".upper() in fld.upper():
                if nameOfNode.upper() == branch[fld].upper():
                    return branch.Name
    return "none"

def findComponentOnBranch(idfVar,typeOfComponent,nameOfBranch):
    branches = idfVar.idfobjects["Branch".upper()]
    for branch in branches:
        if branch.Name.upper() == nameOfBranch.upper():
            flds = branch.fieldnames
            for fld in flds:
                if "object".upper() in fld.upper():
                    if branch[fld].upper() == typeOfComponent.upper():
                        fldWithoutObjectType = fld[0:-11]
                        fldValWithname =  branch[fldWithoutObjectType+"Name"]
                        return fldValWithname
    return "none"

def measHHE06_HtPump(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HHE06','')
    adjustTransformerCapacity(theIdf,oldFileName)
    addHeatPump(theIdf)
    #fixSizeOfHpHeatByClimate(theIdf, bldgCode, cityCode)
    theIdf.saveas(newFileName)

def fixSizeOfHpHeatByClimate(idfVar, bldgCode, cityCode):
    # for selected warm climates, the heat pump heating coil was getting sized at zero causing
    # a fatal error. Instead fix the size at a small capacity.
    cityBldgCombToFixHeatCap = [
                    'RetailStandalone-Miami',
                    'RetailStripmall-Phoenix',
                       ]
    heatDX1s = idfVar.idfobjects["Coil:Heating:DX:SingleSpeed".upper()]
    bldgLoc = bldgCode + '-' + cityCode
    if bldgLoc in cityBldgCombToFixHeatCap:
        for heatDX in heatDX1s:
            heatDX.Gross_Rated_Heating_Capacity = 10.0

def addHeatPump(idfVar):
    alHvacs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    coolDX1s = idfVar.idfobjects["Coil:Cooling:DX:SingleSpeed".upper()]
    coolDX2s = idfVar.idfobjects["Coil:Cooling:DX:TwoSpeed".upper()]
    heatDX1s = idfVar.idfobjects["Coil:Heating:DX:SingleSpeed".upper()]
    coilSysDXs =  idfVar.idfobjects["CoilSystem:Cooling:DX".upper()]
    unitFurnHCs = idfVar.idfobjects['AirLoopHVAC:Unitary:Furnace:HeatCool'.upper()]
    unitHCs = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatCool'.upper()]
    existHCs = unitFurnHCs + unitHCs
    unitHPA2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    unitarySystems = idfVar.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    branches = idfVar.idfobjects["Branch".upper()]
    brnchLsts = idfVar.idfobjects['BranchList'.upper()]
    addHeatingCurves = False
    for alHvac in alHvacs:
        for brnchLst in brnchLsts:
            if brnchLst.Name == alHvac.Branch_List_Name:
                #always safe to assume first branch is the main branch
                for branch in branches:
                    if branch.Name == brnchLst.Branch_1_Name:
#                        print branch
 #                       print branch.Name
 #                       print '  ',branch.Component_2_Object_Type
 #                       if branch.Component_3_Object_Type:
 #                           print '  ',branch.Component_3_Object_Type
 #                       if branch.Component_4_Object_Type:
 #                           print '  ',branch.Component_4_Object_Type
 #                       if branch.Component_5_Object_Type:
 #                           print '  ',branch.Component_5_Object_Type
 #                       if branch.Component_6_Object_Type:
 #                           print '  ',branch.Component_6_Object_Type
                        #  the second component is either the AirLoopHVAC:Unitary.. or the CoilSystem:Cooling:DX
                        # in one odd case in SchoolPrimary has the fan and heating coil before it the CoilSystem:Cooling:DX
                        if branch.Component_2_Object_Type == 'AirLoopHVAC:UnitaryHeatPump:WaterToAir':
                            typeOfAirLoop = branch.Component_2_Object_Type
                            selUnitHPW2A = idfVar.getobject(branch.Component_2_Object_Type.upper(),branch.Component_2_Name)
                            selCoilHtW2A = idfVar.getobject(selUnitHPW2A.Heating_Coil_Object_Type.upper(),selUnitHPW2A.Heating_Coil_Name)
                            selCoilHtW2A.Gross_Rated_Heating_COP = 7.60 #see spreadsheet
                            selCoilClW2A = idfVar.getobject(selUnitHPW2A.Cooling_Coil_Object_Type.upper(),selUnitHPW2A.Cooling_Coil_Name)
                            # note the apartment prototype file shows 10.886 for this value which is probably incorrect
                            if selCoilClW2A.Gross_Rated_Cooling_COP < 6.20:
                                selCoilClW2A.Gross_Rated_Cooling_COP = 6.20
                        elif branch.Component_2_Object_Type == 'AirLoopHVAC:UnitaryHeatPump:AirToAir':
                            typeOfAirLoop = branch.Component_2_Object_Type
                            selUnitHPA2A = idfVar.getobject(branch.Component_2_Object_Type.upper(),branch.Component_2_Name)
                            selHeatDX1 = idfVar.getobject(selUnitHPA2A.Heating_Coil_Object_Type.upper(),selUnitHPA2A.Heating_Coil_Name)
                            selHeatDX1.Gross_Rated_Heating_COP = 5.706 #see spreadsheet (small unit)
                            selCoolDX1 = idfVar.getobject(selUnitHPA2A.Cooling_Coil_Object_Type.upper(),selUnitHPA2A.Cooling_Coil_Name)
                            selCoolDX1.Gross_Rated_Cooling_COP = 5.029 #see spreadsheet (small unit)
                        elif branch.Component_2_Object_Type == 'AirLoopHVAC:UnitaryHeatCool' or branch.Component_2_Object_Type == 'AirLoopHVAC:Unitary:Furnace:HeatCool':
                            for existHC in existHCs:
                                if existHC.Name == branch.Component_2_Name:
                                    addHeatingCurves = True
                                    addHpfromUnitHC(idfVar,existHC)
                                    branch.Component_2_Object_Type = 'AirLoopHVAC:UnitaryHeatPump:AirToAir'
                        elif branch.Component_2_Object_Type == 'CoilSystem:Cooling:DX':
                            addCoilSysHeatDXToBranch(idfVar,branch)
                            addHeatingCurves = True
                        elif branch.Component_4_Object_Type == 'CoilSystem:Cooling:DX':
                            addCoilSysHeatDXToBranch(idfVar,branch)
                            addHeatingCurves = True
    unitHCs[:] =[]
    unitFurnHCs[:]=[]
    # make some general changes for the heat pump
    for heatDX1 in heatDX1s:
        heatDX1.Defrost_Energy_Input_Ratio_Function_of_Temperature_Curve_Name = ''
        heatDX1.Minimum_Outdoor_DryBulb_Temperature_for_Compressor_Operation = -20.0 #minimum value allowed
        heatDX1.Outdoor_DryBulb_Temperature_to_Turn_On_Compressor = ''
        heatDX1.Maximum_Outdoor_DryBulb_Temperature_for_Defrost_Operation = 0.0 #minimum value allowed
        heatDX1.Crankcase_Heater_Capacity = 100.0
        heatDX1.Maximum_Outdoor_DryBulb_Temperature_for_Crankcase_Heater_Operation = 0.0 #minimum value to minimize
        heatDX1.Defrost_Strategy = 'Resistive'
        heatDX1.Defrost_Control = 'OnDemand'
        heatDX1.Defrost_Time_Period_Fraction = ''
        heatDX1.Resistive_Defrost_Heater_Capacity = 'autosize'

    if addHeatingCurves:
        #curves from the
        # qqHPACHeatCapFT
        capTableFT = idfVar.newidfobject('Table:OneIndependentVariable'.upper())
        capTableFT.Name = 'qqHPACHeatCapFT'
        capTableFT.Curve_Type = 'Cubic'
        capTableFT.Interpolation_Method = 'LinearInterpolationOfTable'
        capTableFT.Minimum_Value_of_X = -19.4
        capTableFT.Maximum_Value_of_X = 19.4
        capTableFT.Minimum_Table_Output = ''
        capTableFT.Maximum_Table_Output = ''
        capTableFT.Input_Unit_Type_for_X = 'Temperature'
        capTableFT.Output_Unit_Type = 'Dimensionless'
        capTableFT.Normalization_Reference = ''
        capTableFT.X_Value_1 = -19.4
        capTableFT.Output_Value_1 = 0.6775
        capTableFT.X_Value_2 = -13.9
        capTableFT.Output_Value_2 = 0.8553
        capTableFT.X_Value_3 = -8.3
        capTableFT.Output_Value_3 = 1.0386
        capTableFT.X_Value_4 = -2.8
        capTableFT.Output_Value_4 = 1.1475
        capTableFT.X_Value_5 = 2.8
        capTableFT.Output_Value_5 = 1.1509
        capTableFT.X_Value_6 = 8.3
        capTableFT.Output_Value_6 = 1.0000
        capTableFT.X_Value_7 = 13.9
        capTableFT.Output_Value_7 = 1.1647
        capTableFT.X_Value_8 = 19.4
        capTableFT.Output_Value_8 = 1.3425
        # qqHPACHeatCapFFF
        capFFF = idfVar.newidfobject('Curve:Cubic'.upper())
        capFFF.Name = 'qqHPACHeatCapFFF'
        capFFF.Coefficient1_Constant = 0.84
        capFFF.Coefficient2_x =        0.16
        capFFF.Coefficient3_x2 =       0.0
        capFFF.Coefficient4_x3 =       0.0
        capFFF.Minimum_Value_of_x =    0.5
        capFFF.Maximum_Value_of_x =    1.5
        # qqHPACHeatEIRFT
        eirFT = idfVar.newidfobject('Curve:Cubic'.upper())
        eirFT.Name = 'qqHPACHeatEIRFT'
        eirFT.Coefficient1_Constant = 1.19248
        eirFT.Coefficient2_x =        -0.0300438
        eirFT.Coefficient3_x2 =       0.00103745
        eirFT.Coefficient4_x3 =       -2.3328e-05
        eirFT.Minimum_Value_of_x =    -20.0
        eirFT.Maximum_Value_of_x =    20.0
        # qqHPACHeatEIRFFF
        eirFFF = idfVar.newidfobject('Curve:Quadratic'.upper())
        eirFFF.Name = 'qqHPACHeatEIRFFF'
        eirFFF.Coefficient1_Constant = 1.3824
        eirFFF.Coefficient2_x =        -0.4336
        eirFFF.Coefficient3_x2 =       0.0512
        eirFFF.Minimum_Value_of_x =    0.0
        eirFFF.Maximum_Value_of_x =    1.0
        # qqHPACCOOLPLFFPLR
        fPLR = idfVar.newidfobject('Curve:Quadratic'.upper())
        fPLR.Name = 'qqHPACCOOLPLFFPLR'
        fPLR.Coefficient1_Constant = 0.85
        fPLR.Coefficient2_x =        0.15
        fPLR.Coefficient3_x2 =       0.0
        fPLR.Minimum_Value_of_x =    0.0
        fPLR.Maximum_Value_of_x =    1.0

def addHpfromUnitHC(idfVar,existHC):
    unitHPA2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    heatDX1s = idfVar.idfobjects["Coil:Heating:DX:SingleSpeed".upper()]
    existingFieldNames = existHC.fieldnames
    idfVar.newidfobject('AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper())
    #print existHC.Fan_Placement
    # in all cases original system was BlowThrough
    unitHPA2As[-1].Name = existHC.Name
    unitHPA2As[-1].Availability_Schedule_Name = existHC.Availability_Schedule_Name
    if 'Furnace_Air_Inlet_Node_Name' in existingFieldNames:
        unitHPA2As[-1].Air_Inlet_Node_Name = existHC.Furnace_Air_Inlet_Node_Name
        unitHPA2As[-1].Air_Outlet_Node_Name = existHC.Furnace_Air_Outlet_Node_Name
    else:
        unitHPA2As[-1].Air_Inlet_Node_Name = existHC.Unitary_System_Air_Inlet_Node_Name
        unitHPA2As[-1].Air_Outlet_Node_Name = existHC.Unitary_System_Air_Outlet_Node_Name
    unitHPA2As[-1].Cooling_Supply_Air_Flow_Rate = existHC.Cooling_Supply_Air_Flow_Rate
    unitHPA2As[-1].Heating_Supply_Air_Flow_Rate = existHC.Heating_Supply_Air_Flow_Rate
    unitHPA2As[-1].No_Load_Supply_Air_Flow_Rate = existHC.No_Load_Supply_Air_Flow_Rate
    unitHPA2As[-1].Controlling_Zone_or_Thermostat_Location = existHC.Controlling_Zone_or_Thermostat_Location
    unitHPA2As[-1].Supply_Air_Fan_Object_Type = existHC.Supply_Fan_Object_Type
    unitHPA2As[-1].Supply_Air_Fan_Name = existHC.Supply_Fan_Name
    unitHPA2As[-1].Heating_Coil_Object_Type = 'Coil:Heating:DX:SingleSpeed'
    unitHPA2As[-1].Heating_Coil_Name = existHC.Name + '_hpheat'
    unitHPA2As[-1].Cooling_Coil_Object_Type = existHC.Cooling_Coil_Object_Type
    unitHPA2As[-1].Cooling_Coil_Name = existHC.Cooling_Coil_Name
    unitHPA2As[-1].Supplemental_Heating_Coil_Object_Type = existHC.Heating_Coil_Object_Type
    unitHPA2As[-1].Supplemental_Heating_Coil_Name = existHC.Heating_Coil_Name + '_SupHt'
    unitHPA2As[-1].Maximum_Supply_Air_Temperature_from_Supplemental_Heater = existHC.Maximum_Supply_Air_Temperature
    unitHPA2As[-1].Maximum_Outdoor_Dry_Bulb_Temperature_for_Supplemental_Heater_Operation = 0
    unitHPA2As[-1].Fan_Placement = existHC.Fan_Placement
    unitHPA2As[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name =  existHC.Supply_Air_Fan_Operating_Mode_Schedule_Name
    unitHPA2As[-1].Dehumidification_Control_Type = existHC.Dehumidification_Control_Type
    idfVar.newidfobject('Coil:Heating:DX:SingleSpeed'.upper())
    heatDX1s[-1].Name = existHC.Name + '_hpheat'
    fan = idfVar.getobject(existHC.Supply_Fan_Object_Type.upper(),existHC.Supply_Fan_Name)
    coolCoil = idfVar.getobject(existHC.Cooling_Coil_Object_Type.upper(),existHC.Cooling_Coil_Name)
    #print "Type of cool coil in addHpfromUnitHC:, ", existHC.Cooling_Coil_Object_Type
    #print coolCoil.Gross_Rated_Cooling_COP
    origCoolCOP = coolCoil.Gross_Rated_Cooling_COP
    if origCoolCOP not in OrigCOPtoEquipClass.keys():
        print "Did not find ", origCoolCOP, inFileName, coolCoil.Name
    equipClass = OrigCOPtoEquipClass[origCoolCOP]
    if 'twospeed' in existHC.Cooling_Coil_Object_Type.lower():
        intStatic,newHiCOP,newLowCOP = getClassTypeToCOPs(equipClass,coolCoil) # was intStatic,newHiCOP,newLowCOP = classTypeToCOPs[(equipClass,curveType)]
        coolCoil.High_Speed_Gross_Rated_Cooling_COP = newHiCOP
        coolCoil.Low_Speed_Gross_Rated_Cooling_COP = newLowCOP
        coolCoil.Unit_Internal_Static_Air_Pressure = intStatic
    else: #single
        coolCoil.Gross_Rated_Cooling_COP = classTypeToCoolCOP[equipClass]
    heatCoil = idfVar.getobject('Coil:Heating:DX:SingleSpeed'.upper(),existHC.Name + '_hpheat')
    supHeatCoil = idfVar.getobject(existHC.Heating_Coil_Object_Type.upper(),existHC.Heating_Coil_Name)
    supHeatCoil.Name = unitHPA2As[-1].Supplemental_Heating_Coil_Name
    #print fan
    #print heatCoil
    #print coolCoil
    #print supHeatCoil
    #
    #print existHC.Name
    #print '  ',existHC.Unitary_System_Air_Inlet_Node_Name
    #print '  ',existHC.Unitary_System_Air_Outlet_Node_Name
    #print fan.Name
    #print '  ',fan.Air_Inlet_Node_Name
    #print '  ',fan.Air_Outlet_Node_Name
    #print coolCoil.Name
    #print '  ',coolCoil.Air_Inlet_Node_Name
    #print '  ',coolCoil.Air_Outlet_Node_Name
    #print heatCoil.Name
    #print '  ',heatCoil.Air_Inlet_Node_Name
    #print '  ',heatCoil.Air_Outlet_Node_Name
    #print supHeatCoil.Name
    #print '  ',supHeatCoil.Air_Inlet_Node_Name
    #print '  ',supHeatCoil.Air_Outlet_Node_Name
    coolCoil.Air_Inlet_Node_Name = fan.Air_Outlet_Node_Name
    coolCoil.Air_Outlet_Node_Name = existHC.Name + '_heatCoilIn'
    heatCoil.Air_Inlet_Node_Name = existHC.Name + '_heatCoilIn'
    heatCoil.Air_Outlet_Node_Name = existHC.Name + '_supHeatCoilIn'
    supHeatCoil.Air_Inlet_Node_Name = existHC.Name + '_supHeatCoilIn'
    supHeatCoil.Air_Outlet_Node_Name = unitHPA2As[-1].Air_Outlet_Node_Name
    heatCoil.Availability_Schedule_Name = existHC.Availability_Schedule_Name
    heatCoil.Gross_Rated_Heating_Capacity = 'AUTOSIZE'
    heatCoil.Gross_Rated_Heating_COP = classTypeToHeatCOP[equipClass]
    heatCoil.Rated_Air_Flow_Rate = 'AUTOSIZE'
    heatCoil.Rated_Supply_Fan_Power_Per_Volume_Flow_Rate = ''
    heatCoil.Heating_Capacity_Function_of_Temperature_Curve_Name = 'qqHPACHeatCapFT'
    heatCoil.Heating_Capacity_Function_of_Flow_Fraction_Curve_Name = 'qqHPACHeatCapFFF'
    heatCoil.Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qqHPACHeatEIRFT'
    heatCoil.Energy_Input_Ratio_Function_of_Flow_Fraction_Curve_Name = 'qqHPACHeatEIRFFF'
    heatCoil.Part_Load_Fraction_Correlation_Curve_Name = 'qqHPACCOOLPLFFPLR'

def addCoilSysHeatDXToBranch(idfVar,origBranch):
    coilSysHeats = idfVar.idfobjects['CoilSystem:Heating:DX'.upper()]
    heatDX1s = idfVar.idfobjects["Coil:Heating:DX:SingleSpeed".upper()]
    stPtMnMixAirs = idfVar.idfobjects["SetpointManager:MixedAir".upper()]
    stPtMnWarmTempFlows = idfVar.idfobjects["SetpointManager:WarmestTemperatureFlow".upper()]
    if 'Coil:Heating' in origBranch.Component_2_Object_Type:
        supHeatCoil = idfVar.getobject(origBranch.Component_2_Object_Type.upper(),origBranch.Component_2_Name)
        origHeatCoilOrder = 2
    elif 'Coil:Heating' in origBranch.Component_3_Object_Type:
        supHeatCoil = idfVar.getobject(origBranch.Component_3_Object_Type.upper(),origBranch.Component_3_Name)
        origHeatCoilOrder = 3
    elif 'Coil:Heating' in origBranch.Component_4_Object_Type:
        supHeatCoil = idfVar.getobject(origBranch.Component_4_Object_Type.upper(),origBranch.Component_4_Name)
        origHeatCoilOrder = 4
    if 'Fan' in origBranch.Component_2_Object_Type:
        fan = idfVar.getobject(origBranch.Component_2_Object_Type.upper(),origBranch.Component_2_Name)
        origFanOrder = 2
    elif 'Fan' in origBranch.Component_3_Object_Type:
        fan = idfVar.getobject(origBranch.Component_3_Object_Type.upper(),origBranch.Component_3_Name)
        origFanOrder = 3
    elif 'Fan' in origBranch.Component_4_Object_Type:
        fan = idfVar.getobject(origBranch.Component_4_Object_Type.upper(),origBranch.Component_4_Name)
        origFanOrder = 4
    if 'CoilSystem:Cooling' in origBranch.Component_2_Object_Type:
        coilSysCool = idfVar.getobject(origBranch.Component_2_Object_Type.upper(),origBranch.Component_2_Name)
        origCoolCoilOrder = 2
    elif 'CoilSystem:Cooling' in origBranch.Component_3_Object_Type:
        coilSysCool = idfVar.getobject(origBranch.Component_3_Object_Type.upper(),origBranch.Component_3_Name)
        origCoolCoilOrder = 3
    elif 'CoilSystem:Cooling' in origBranch.Component_4_Object_Type:
        coilSysCool = idfVar.getobject(origBranch.Component_4_Object_Type.upper(),origBranch.Component_4_Name)
        origCoolCoilOrder = 4
    #print "CoilSysDX branch order (heat, fan, cool): ", origHeatCoilOrder, origFanOrder, origCoolCoilOrder
    #print supHeatCoil
    #print fan
    #print coilSysCool
    selCoolDX = idfVar.getobject(coilSysCool.Cooling_Coil_Object_Type.upper(),coilSysCool.Cooling_Coil_Name)
    #print "Type of cool coil in addCoilSysHeatDXToBranch:, ", coilSysCool.Cooling_Coil_Object_Type
    #print selCoolDX
    if 'Single' in coilSysCool.Cooling_Coil_Object_Type:
        #print coilSysCool.Cooling_Coil_Object_Type, ':  ',selCoolDX.Gross_Rated_Cooling_COP
        origCoolCOP = selCoolDX.Gross_Rated_Cooling_COP
    else:
        #print coilSysCool.Cooling_Coil_Object_Type, ':  ',selCoolDX.High_Speed_Gross_Rated_Cooling_COP, '   /   ',selCoolDX.Low_Speed_Gross_Rated_Cooling_COP
        origCoolCOP = selCoolDX.High_Speed_Gross_Rated_Cooling_COP
    if origCoolCOP not in OrigCOPtoEquipClass.keys():
        print "Did not find ", origCoolCOP, selCoolDX.Name
    equipClass = OrigCOPtoEquipClass[origCoolCOP]
    if 'Single' in coilSysCool.Cooling_Coil_Object_Type:
        selCoolDX.Gross_Rated_Cooling_COP = classTypeToCoolCOP[equipClass]
    else:
        intStatic,newHiCOP,newLowCOP = getClassTypeToCOPs(equipClass,selCoolDX) # was intStatic,newHiCOP,newLowCOP = classTypeToCOPs[(equipClass,curveType)]
        selCoolDX.High_Speed_Gross_Rated_Cooling_COP = newHiCOP
        selCoolDX.Low_Speed_Gross_Rated_Cooling_COP = newLowCOP
        selCoolDX.Unit_Internal_Static_Air_Pressure = intStatic
    #selCoolDX.Gross_Rated_Cooling_COP = 5.029 #see spreadsheet (small unit)
    idfVar.newidfobject('CoilSystem:Heating:DX'.upper())
    coilSysHeats[-1].Name = coilSysCool.Name + '_coilSysHeatHP'
    coilSysHeats[-1].Availability_Schedule_Name = coilSysCool.Availability_Schedule_Name
    coilSysHeats[-1].Heating_Coil_Object_Type = 'Coil:Heating:DX:SingleSpeed'
    coilSysHeats[-1].Heating_Coil_Name = coilSysCool.Name + '_HpHt'
    idfVar.newidfobject('Coil:Heating:DX:SingleSpeed'.upper())
    heatDX1s[-1].Name = coilSysCool.Name + '_HpHt'
    heatDX1s[-1].Availability_Schedule_Name = coilSysCool.Availability_Schedule_Name
    heatDX1s[-1].Gross_Rated_Heating_Capacity = 'AUTOSIZE'
    heatDX1s[-1].Gross_Rated_Heating_COP = classTypeToHeatCOP[equipClass]
    heatDX1s[-1].Rated_Air_Flow_Rate = 'AUTOSIZE'
    heatDX1s[-1].Rated_Supply_Fan_Power_Per_Volume_Flow_Rate = ''
    heatDX1s[-1].Heating_Capacity_Function_of_Temperature_Curve_Name = 'qqHPACHeatCapFT'
    heatDX1s[-1].Heating_Capacity_Function_of_Flow_Fraction_Curve_Name = 'qqHPACHeatCapFFF'
    heatDX1s[-1].Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qqHPACHeatEIRFT'
    heatDX1s[-1].Energy_Input_Ratio_Function_of_Flow_Fraction_Curve_Name = 'qqHPACHeatEIRFFF'
    heatDX1s[-1].Part_Load_Fraction_Correlation_Curve_Name = 'qqHPACCOOLPLFFPLR'
    if origHeatCoilOrder == 3 and origCoolCoilOrder == 4:
        #fix related to coil not getting sized properly so cooling coil is moved forward
        newComponent_2_Outlet_Node_Name = origBranch.Component_4_Inlet_Node_Name
        # move cooling coil first
        newComponent_3_Object_Type = origBranch.Component_4_Object_Type
        newComponent_3_Name = origBranch.Component_4_Name
        newComponent_3_Inlet_Node_Name = origBranch.Component_4_Inlet_Node_Name
        newComponent_3_Outlet_Node_Name = origBranch.Component_3_Inlet_Node_Name
        newComponent_3_Branch_Control_Type = origBranch.Component_4_Branch_Control_Type
        # now place the CoilSystem:Heating:DX in that position
        newComponent_4_Object_Type = 'CoilSystem:Heating:DX'
        newComponent_4_Name = coilSysHeats[-1].Name
        newComponent_4_Inlet_Node_Name = origBranch.Component_3_Inlet_Node_Name
        newComponent_4_Outlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
        newComponent_4_Branch_Control_Type = 'Passive'
        # move existing heating coil to be supplementary coil
        newComponent_5_Object_Type = origBranch.Component_3_Object_Type
        newComponent_5_Name = origBranch.Component_3_Name
        newComponent_5_Inlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
        newComponent_5_Outlet_Node_Name = origBranch.Component_4_Outlet_Node_Name
        newComponent_5_Branch_Control_Type = origBranch.Component_3_Branch_Control_Type

        # now set the actual values (this was delayed to make sure not overwriting anything)
        origBranch.Component_2_Outlet_Node_Name = newComponent_2_Outlet_Node_Name

        origBranch.Component_3_Object_Type = newComponent_3_Object_Type
        origBranch.Component_3_Name = newComponent_3_Name
        origBranch.Component_3_Inlet_Node_Name = newComponent_3_Inlet_Node_Name
        origBranch.Component_3_Outlet_Node_Name = newComponent_3_Outlet_Node_Name
        origBranch.Component_3_Branch_Control_Type = newComponent_3_Branch_Control_Type

        origBranch.Component_4_Object_Type = newComponent_4_Object_Type
        origBranch.Component_4_Name = newComponent_4_Name
        origBranch.Component_4_Inlet_Node_Name = newComponent_4_Inlet_Node_Name
        origBranch.Component_4_Outlet_Node_Name = newComponent_4_Outlet_Node_Name
        origBranch.Component_4_Branch_Control_Type = newComponent_4_Branch_Control_Type

        origBranch.Component_5_Object_Type = newComponent_5_Object_Type
        origBranch.Component_5_Name = newComponent_5_Name
        origBranch.Component_5_Inlet_Node_Name = newComponent_5_Inlet_Node_Name
        origBranch.Component_5_Outlet_Node_Name = newComponent_5_Outlet_Node_Name
        origBranch.Component_5_Branch_Control_Type = newComponent_5_Branch_Control_Type

        # add nodes to the heating coil object
        heatDX1s[-1].Air_Inlet_Node_Name = origBranch.Component_4_Inlet_Node_Name
        heatDX1s[-1].Air_Outlet_Node_Name = origBranch.Component_4_Outlet_Node_Name
        # match other node names
        fan.Air_Outlet_Node_Name = origBranch.Component_3_Inlet_Node_Name
        for stPtMnMixAir in stPtMnMixAirs:
            if stPtMnMixAir.Setpoint_Node_or_NodeList_Name == origBranch.Component_2_Inlet_Node_Name:
                stPtMnMixAir.Fan_Outlet_Node_Name = origBranch.Component_3_Inlet_Node_Name
##            if stPtMnMixAir.Reference_Setpoint_Node_Name ==  origBranch.origBranch.Component_5_Outlet_Node_Name
        supHeatCoil.Air_Inlet_Node_Name = origBranch.Component_5_Inlet_Node_Name
        supHeatCoil.Air_Outlet_Node_Name = origBranch.Component_5_Outlet_Node_Name
        supHeatCoil.Temperature_Setpoint_Node_Name = origBranch.Component_5_Outlet_Node_Name
        coilSysCool.DX_Cooling_Coil_System_Outlet_Node_Name = origBranch.Component_4_Inlet_Node_Name
        coilSysCool.DX_Cooling_Coil_System_Sensor_Node_Name = origBranch.Component_4_Inlet_Node_Name
        selCoolDX.Air_Outlet_Node_Name = origBranch.Component_4_Inlet_Node_Name
        for stPtMnMixAir in stPtMnMixAirs:
            if stPtMnMixAir.Setpoint_Node_or_NodeList_Name == origBranch.Component_3_Inlet_Node_Name:
                stPtMnMixAir.Setpoint_Node_or_NodeList_Name = origBranch.Component_4_Inlet_Node_Name
                stPtMnMixAir.Name = stPtMnMixAir.Name + "_ForCoolC"

#        #reset the node that is controlling the cooling coil
#        for stPtMnWarmTempFlow in stPtMnWarmTempFlows:
#            if stPtMnWarmTempFlow.Setpoint_Node_or_NodeList_Name == origBranch.Component_5_Outlet_Node_Name:
#                stPtMnWarmTempFlow.Setpoint_Node_or_NodeList_Name = origBranch.Component_3_Outlet_Node_Name
#        #fix
        idfVar.newidfobject('SetpointManager:MixedAir'.upper())
        stPtMnMixAirs[-1].Name = coilSysCool.Name + '_coilSysHeatHP_StPtMan'
        stPtMnMixAirs[-1].Control_Variable = 'Temperature'
        stPtMnMixAirs[-1].Reference_Setpoint_Node_Name = origBranch.Component_5_Outlet_Node_Name
        stPtMnMixAirs[-1].Fan_Inlet_Node_Name = fan.Air_Inlet_Node_Name
        stPtMnMixAirs[-1].Fan_Outlet_Node_Name = fan.Air_Inlet_Node_Name
        stPtMnMixAirs[-1].Setpoint_Node_or_NodeList_Name = origBranch.Component_5_Inlet_Node_Name


    elif origHeatCoilOrder == 3: #most common configuration usually has the cooling coil second and fan last
        # move last component, one position further
        origBranch.Component_5_Object_Type = origBranch.Component_4_Object_Type
        origBranch.Component_5_Name = origBranch.Component_4_Name
        origBranch.Component_5_Inlet_Node_Name = origBranch.Component_4_Inlet_Node_Name
        origBranch.Component_5_Outlet_Node_Name = origBranch.Component_4_Outlet_Node_Name
        origBranch.Component_5_Branch_Control_Type = origBranch.Component_4_Branch_Control_Type
        # move existing heating coil to be supplementary coil
        origBranch.Component_4_Object_Type = origBranch.Component_3_Object_Type
        origBranch.Component_4_Name = origBranch.Component_3_Name
        origBranch.Component_4_Inlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
        origBranch.Component_4_Outlet_Node_Name = origBranch.Component_3_Outlet_Node_Name
        origBranch.Component_4_Branch_Control_Type = origBranch.Component_3_Branch_Control_Type
        # now place the CoilSystem:Heating:DX in that position
        origBranch.Component_3_Object_Type = 'CoilSystem:Heating:DX'
        origBranch.Component_3_Name = coilSysHeats[-1].Name
        origBranch.Component_3_Inlet_Node_Name = origBranch.Component_2_Outlet_Node_Name #match the outlet
        origBranch.Component_3_Outlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
        origBranch.Component_3_Branch_Control_Type = 'Passive'
        # add nodes to the heating coil object
        heatDX1s[-1].Air_Inlet_Node_Name = origBranch.Component_2_Outlet_Node_Name
        heatDX1s[-1].Air_Outlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
        # fix the nodes on the previous ojbect
        if origCoolCoilOrder == 2:
            # print supHeatCoil
            if origBranch.Component_2_Object_Type == 'Coil:Heating:Gas':
                if supHeatCoil.Temperature_Setpoint_Node_Name == supHeatCoil.Air_Inlet_Node_Name:
                    supHeatCoil.Temperature_Setpoint_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
            supHeatCoil.Air_Inlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'
#        elif origFanOrder == 2:                                                         #fix on March 3, 2015
#            fan.Air_Outlet_Node_Name = coilSysHeats[-1].Name + '_OutletNode'            #fix on March 3, 2015
        if origBranch.Component_4_Object_Type == 'Coil:Heating:Gas':                     #fix on March 3, 2015
            supHeatCoil.Air_Inlet_Node_Name = origBranch.Component_4_Inlet_Node_Name     #fix on March 3, 2015
        # add SetpointManager:MixedAir to new setpoint node on heating coil
        # copy from existing one
        if origBranch.Component_2_Object_Type == 'Coil:Heating:Gas':
            supCoilStPtNdNm = supHeatCoil.Temperature_Setpoint_Node_Name
        else:
            supCoilStPtNdNm = supHeatCoil.Air_Outlet_Node_Name
        for stPtMnMixAir in stPtMnMixAirs:
            if stPtMnMixAir.Setpoint_Node_or_NodeList_Name == supCoilStPtNdNm:
                foundStPtMnMixAir = stPtMnMixAir
                break
        idfVar.newidfobject('SetpointManager:MixedAir'.upper())
        stPtMnMixAirs[-1].Name = coilSysCool.Name + '_coilSysHeatHP_StPtMan'
        stPtMnMixAirs[-1].Control_Variable = foundStPtMnMixAir.Control_Variable
        stPtMnMixAirs[-1].Reference_Setpoint_Node_Name = foundStPtMnMixAir.Reference_Setpoint_Node_Name
        stPtMnMixAirs[-1].Fan_Inlet_Node_Name = foundStPtMnMixAir.Fan_Inlet_Node_Name
        stPtMnMixAirs[-1].Fan_Outlet_Node_Name = foundStPtMnMixAir.Fan_Outlet_Node_Name
        stPtMnMixAirs[-1].Setpoint_Node_or_NodeList_Name = coilSysHeats[-1].Name + '_OutletNode'

def measHS03_GSHP(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS03','')
    adjustTransformerCapacity(theIdf,oldFileName)
    bldgCodesUnitDX = {'ApartmentMidRise':'AirLoopHVAC:Unitary:Furnace:HeatCool',
             'ApartmentHighRise':'AirLoopHVAC:UnitaryHeatPump:WaterToAir',
             'OfficeSmall':'AirLoopHVAC:UnitaryHeatPump:AirToAir',
             #'RetailStandalone':'AirLoopHVAC:UnitaryHeatCool', change due to 90.1-2013 files on 4/20/2015
             #'RetailStripmall':'AirLoopHVAC:UnitaryHeatCool', change due to 90.1-2013 files on 4/20/2015
             'Warehouse':'AirLoopHVAC:Unitary:Furnace:HeatCool' }
    coolDX1s = theIdf.idfobjects["Coil:Cooling:DX:SingleSpeed".upper()]
    coolDX2s = theIdf.idfobjects["Coil:Cooling:DX:TwoSpeed".upper()]
    heatDX1s = theIdf.idfobjects["Coil:Heating:DX:SingleSpeed".upper()]
    fanVaris = theIdf.idfobjects["Fan:VariableVolume".upper()]
    fanCVs = theIdf.idfobjects["Fan:ConstantVolume".upper()]
    fanOnOffs = theIdf.idfobjects["Fan:OnOff".upper()]
    zoneEquipLists = theIdf.idfobjects["ZoneHVAC:EquipmentList".upper()]
    airTemUnCtrlds = theIdf.idfobjects["AirTerminal:SingleDuct:Uncontrolled".upper()]
    PTACs = theIdf.idfobjects["ZoneHVAC:PackagedTerminalAirConditioner".upper()]
    PTACnames = [p.Cooling_Coil_Name for p in PTACs]
    PTACfanNames = [p.Supply_Air_Fan_Name for p in PTACs]
    coilSysDXs =  theIdf.idfobjects["CoilSystem:Cooling:DX".upper()]
    unitarySystems = theIdf.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    setManMixAirs = theIdf.idfobjects['SetpointManager:MixedAir'.upper()]
    branches = theIdf.idfobjects['Branch'.upper()]
    #the water to air heat pumps that need to be created
    wahpCls = theIdf.idfobjects["Coil:Cooling:WaterToAirHeatPump:EquationFit".upper()]
    wahpHts = theIdf.idfobjects["Coil:Heating:WaterToAirHeatPump:EquationFit".upper()]
    #get the map from zone to system
    zoneToSys = associateZoneWithSys(theIdf)
    #now do the AirLoopHVAC:Unitary objects
    unitWaterToAirs = theIdf.idfobjects['AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper()]
    unitAirToAirs = theIdf.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    #since EnergyPlus can have either AirLoopHVAC:UnitaryHeatCool or AirLoopHVAC:Unitary:Furnace:HeatCool be the same objects:
    unitHeatCools = []
    if bldgCodesUnitDX[bldgCode] == 'AirLoopHVAC:Unitary:Furnace:HeatCool':
        unitHeatCools = theIdf.idfobjects["AirLoopHVAC:Unitary:Furnace:HeatCool".upper()]
    if bldgCodesUnitDX[bldgCode] == 'AirLoopHVAC:UnitaryHeatCool':
        unitHeatCools = theIdf.idfobjects["AirLoopHVAC:UnitaryHeatCool".upper()]
    airLoopHCfanNames= [al.Supply_Fan_Name for al in unitHeatCools]
    sizSystems = theIdf.idfobjects['Sizing:System'.upper()]
    emsSensors = theIdf.idfobjects['EnergyManagementSystem:Sensor'.upper()]
    ##print airLoopHCfanNames
    #convert any Fan:VariableVolume in Fan:OnOff
    for fanVari in fanVaris:
        theIdf.newidfobject('Fan:OnOff'.upper())
        fanOnOffs[-1].Name = fanVari.Name
        fanOnOffs[-1].Availability_Schedule_Name = fanVari.Availability_Schedule_Name
        fanOnOffs[-1].Fan_Total_Efficiency = fanVari.Fan_Total_Efficiency * 1.12
        fanOnOffs[-1].Pressure_Rise = fanVari.Pressure_Rise
        fanOnOffs[-1].Maximum_Flow_Rate = fanVari.Maximum_Flow_Rate
        fanOnOffs[-1].Motor_Efficiency = fanVari.Motor_Efficiency
        fanOnOffs[-1].Motor_In_Airstream_Fraction = fanVari.Motor_In_Airstream_Fraction
        fanOnOffs[-1].Air_Inlet_Node_Name = fanVari.Air_Inlet_Node_Name
        fanOnOffs[-1].Air_Outlet_Node_Name = fanVari.Air_Outlet_Node_Name
        fanOnOffs[-1].Fan_Power_Ratio_Function_of_Speed_Ratio_Curve_Name = ''
        fanOnOffs[-1].Fan_Efficiency_Ratio_Function_of_Speed_Ratio_Curve_Name = ''
        fanOnOffs[-1].EndUse_Subcategory = fanVari.EndUse_Subcategory
    fanVaris[:] = []
    coilSysDXfans = []
    for coilSysDX in coilSysDXs:
        fanType,foundFan = findFanNear(theIdf,coilSysDX.Name)
        if foundFan:
            coilSysDXfans.append(foundFan.Name)
    fanNamesToReplace = PTACfanNames + airLoopHCfanNames + coilSysDXfans
    ##print fanNamesToReplace
    for fanCV in fanCVs:
        if fanCV.Name in fanNamesToReplace:
            theIdf.newidfobject('Fan:OnOff'.upper())
            fanOnOffs[-1].Name = fanCV.Name
            fanOnOffs[-1].Availability_Schedule_Name = fanCV.Availability_Schedule_Name
            fanOnOffs[-1].Fan_Total_Efficiency = fanCV.Fan_Total_Efficiency * 1.12
            fanOnOffs[-1].Pressure_Rise = fanCV.Pressure_Rise
            fanOnOffs[-1].Maximum_Flow_Rate = fanCV.Maximum_Flow_Rate
            fanOnOffs[-1].Motor_Efficiency = fanCV.Motor_Efficiency
            fanOnOffs[-1].Motor_In_Airstream_Fraction = fanCV.Motor_In_Airstream_Fraction
            fanOnOffs[-1].Air_Inlet_Node_Name = fanCV.Air_Inlet_Node_Name
            fanOnOffs[-1].Air_Outlet_Node_Name = fanCV.Air_Outlet_Node_Name
            fanOnOffs[-1].Fan_Power_Ratio_Function_of_Speed_Ratio_Curve_Name = ''
            fanOnOffs[-1].Fan_Efficiency_Ratio_Function_of_Speed_Ratio_Curve_Name = ''
            fanOnOffs[-1].EndUse_Subcategory = fanCV.EndUse_Subcategory
    for fanName in fanNamesToReplace:
        fanToRemove = theIdf.getobject("Fan:ConstantVolume".upper(),fanName)
        ##print fanName,fanToRemove
        if fanToRemove:
            theIdf.removeidfobject(fanToRemove)
    if 'HeatCool' in bldgCodesUnitDX[bldgCode]:  # AirLoopHVAC:Unitary:Furnace:HeatCool or AirLoopHVAC:UnitaryHeatCool
        # create heating and cooling coils for each cooling coil
        for coolDX1 in coolDX1s:
            theIdf.newidfobject('Coil:Cooling:WaterToAirHeatPump:EquationFit'.upper())
            wahpCls[-1].Name = coolDX1.Name
            wahpCls[-1].Water_Inlet_Node_Name = coolDX1.Name + '_CoolWaterInlet'
            wahpCls[-1].Water_Outlet_Node_Name = coolDX1.Name + '_CoolWaterOutlet'
            wahpCls[-1].Air_Inlet_Node_Name = coolDX1.Air_Inlet_Node_Name
            wahpCls[-1].Air_Outlet_Node_Name = coolDX1.Air_Outlet_Node_Name + '_between'
            theIdf.newidfobject('Coil:Heating:WaterToAirHeatPump:EquationFit'.upper())
            wahpHts[-1].Name = coolDX1.Name + '_Heat'
            wahpHts[-1].Water_Inlet_Node_Name = coolDX1.Name + '_HeatWaterInlet'
            wahpHts[-1].Water_Outlet_Node_Name = coolDX1.Name + '_HeatWaterOutlet'
            wahpHts[-1].Air_Inlet_Node_Name = coolDX1.Air_Outlet_Node_Name + '_between'
            wahpHts[-1].Air_Outlet_Node_Name = coolDX1.Air_Outlet_Node_Name
        ##for coolDX2 in coolDX2s:
        ##    theIdf.newidfobject('Coil:Cooling:WaterToAirHeatPump:EquationFit'.upper())
        ##    wahpCls[-1].Name = coolDX2.Name
        ##    wahpCls[-1].Water_Inlet_Node_Name = coolDX2.Name + '_CoolWaterInlet'
        ##    wahpCls[-1].Water_Outlet_Node_Name = coolDX2.Name + '_CoolWaterOutlet'
        ##    wahpCls[-1].Air_Inlet_Node_Name = coolDX2.Air_Inlet_Node_Name
        ##    wahpCls[-1].Air_Outlet_Node_Name = coolDX2.Air_Outlet_Node_Name + '_between'
    elif 'AirToAir' in bldgCodesUnitDX[bldgCode]: #AirLoopHVAC:UnitaryHeatPump:AirToAir
        # cooling coils for each cooling coil
        for coolDX1 in coolDX1s:
            theIdf.newidfobject('Coil:Cooling:WaterToAirHeatPump:EquationFit'.upper())
            wahpCls[-1].Name = coolDX1.Name
            wahpCls[-1].Water_Inlet_Node_Name = coolDX1.Name + '_WaterInlet'
            wahpCls[-1].Water_Outlet_Node_Name = coolDX1.Name + '_WaterOutlet'
            wahpCls[-1].Air_Inlet_Node_Name = coolDX1.Air_Inlet_Node_Name
            #wahpCls[-1].Air_Outlet_Node_Name = coolDX1.Air_Inlet_Node_Name + 'HeatIn'
            wahpCls[-1].Air_Outlet_Node_Name = coolDX1.Air_Outlet_Node_Name
        # heating coils for each cooling coil
        for heatDX1 in heatDX1s:
            theIdf.newidfobject('Coil:Heating:WaterToAirHeatPump:EquationFit'.upper())
            wahpHts[-1].Name = heatDX1.Name + '_Heat'
            wahpHts[-1].Water_Inlet_Node_Name = heatDX1.Name + '_WaterInlet'
            wahpHts[-1].Water_Outlet_Node_Name = heatDX1.Name + '_WaterOutlet'
            #wahpHts[-1].Air_Inlet_Node_Name = heatDX1.Air_Inlet_Node_Name + 'HeatIn'
            wahpHts[-1].Air_Inlet_Node_Name = heatDX1.Air_Inlet_Node_Name
            wahpHts[-1].Air_Outlet_Node_Name = heatDX1.Air_Outlet_Node_Name
    else:   #'AirLoopHVAC:UnitaryHeatPump:WaterToAir' exclude buildings that already have water to air heat pumps (large apartment)
        print "" #do nothing
    for branch in branches:
        for fld in branch.fieldnames:
            if branch[fld] == 'AirLoopHVAC:UnitaryHeatPump:AirToAir':
                branch[fld] = 'AirLoopHVAC:UnitaryHeatPump:WaterToAir'
            if branch[fld] == 'AirLoopHVAC:Unitary:Furnace:HeatCool':
                branch[fld] = 'AirLoopHVAC:UnitaryHeatPump:WaterToAir'
            if branch[fld] == 'AirLoopHVAC:UnitaryHeatCool':
                branch[fld] = 'AirLoopHVAC:UnitaryHeatPump:WaterToAir'
    for unitAirToAir in unitAirToAirs:
        theIdf.newidfobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper())
        unitWaterToAirs[-1].Name = unitAirToAir.Name
        unitWaterToAirs[-1].Availability_Schedule_Name = unitAirToAir.Availability_Schedule_Name
        unitWaterToAirs[-1].Air_Inlet_Node_Name = unitAirToAir.Air_Inlet_Node_Name
        unitWaterToAirs[-1].Air_Outlet_Node_Name = unitAirToAir.Air_Outlet_Node_Name
        unitWaterToAirs[-1].Supply_Air_Flow_Rate = unitAirToAir.Cooling_Supply_Air_Flow_Rate
        unitWaterToAirs[-1].Controlling_Zone_or_Thermostat_Location = unitAirToAir.Controlling_Zone_or_Thermostat_Location
        unitWaterToAirs[-1].Supply_Air_Fan_Object_Type = 'Fan:OnOff' #force a difference kind of fan
        unitWaterToAirs[-1].Supply_Air_Fan_Name = unitAirToAir.Supply_Air_Fan_Name
        unitWaterToAirs[-1].Heating_Coil_Object_Type = 'Coil:Heating:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Heating_Coil_Name = unitAirToAir.Heating_Coil_Name + '_Heat'
        unitWaterToAirs[-1].Heating_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Cooling_Coil_Object_Type = 'Coil:Cooling:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Cooling_Coil_Name = unitAirToAir.Cooling_Coil_Name # this this include?  '_Cool'
        unitWaterToAirs[-1].Cooling_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Maximum_Cycling_Rate = '2.5'  #default value
        unitWaterToAirs[-1].Heat_Pump_Time_Constant = '60' #default value
        unitWaterToAirs[-1].Fraction_of_On_Cycle_Power_Use = '0.01' #default value
        unitWaterToAirs[-1].Heat_Pump_Fan_Delay_Time = '60' #default value
        unitWaterToAirs[-1].Supplemental_Heating_Coil_Object_Type = unitAirToAir.Supplemental_Heating_Coil_Object_Type
        unitWaterToAirs[-1].Supplemental_Heating_Coil_Name = unitAirToAir.Supplemental_Heating_Coil_Name
        unitWaterToAirs[-1].Maximum_Supply_Air_Temperature_from_Supplemental_Heater = unitAirToAir.Maximum_Supply_Air_Temperature_from_Supplemental_Heater
        unitWaterToAirs[-1].Maximum_Outdoor_Dry_Bulb_Temperature_for_Supplemental_Heater_Operation = unitAirToAir.Maximum_Outdoor_Dry_Bulb_Temperature_for_Supplemental_Heater_Operation
        unitWaterToAirs[-1].Outdoor_Dry_Bulb_Temperature_Sensor_Node_Name = ''
        unitWaterToAirs[-1].Fan_Placement = unitAirToAir.Fan_Placement
        unitWaterToAirs[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name = unitAirToAir.Supply_Air_Fan_Operating_Mode_Schedule_Name
        unitWaterToAirs[-1].Dehumidification_Control_Type = unitAirToAir.Dehumidification_Control_Type
        unitWaterToAirs[-1].Heat_Pump_Coil_Water_Flow_Mode = 'Cycling' #default
    unitAirToAirs[:] = []
    for unitHeatCool in unitHeatCools:
        theIdf.newidfobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper())
        existingFieldNames = unitHeatCool.fieldnames
        unitWaterToAirs[-1].Name = unitHeatCool.Name
        #print 'unitHeatCool.Name: ', unitHeatCool.Name
        unitWaterToAirs[-1].Availability_Schedule_Name = unitHeatCool.Availability_Schedule_Name
        if 'Furnace_Air_Inlet_Node_Name' in existingFieldNames:
            unitWaterToAirs[-1].Air_Inlet_Node_Name = unitHeatCool.Furnace_Air_Inlet_Node_Name
            unitWaterToAirs[-1].Air_Outlet_Node_Name = unitHeatCool.Furnace_Air_Outlet_Node_Name
        else:
            unitWaterToAirs[-1].Air_Inlet_Node_Name = unitHeatCool.Unitary_System_Air_Inlet_Node_Name
            unitWaterToAirs[-1].Air_Outlet_Node_Name = unitHeatCool.Unitary_System_Air_Outlet_Node_Name
        unitWaterToAirs[-1].Supply_Air_Flow_Rate = unitHeatCool.Cooling_Supply_Air_Flow_Rate
        unitWaterToAirs[-1].Controlling_Zone_or_Thermostat_Location = unitHeatCool.Controlling_Zone_or_Thermostat_Location
        unitWaterToAirs[-1].Supply_Air_Fan_Object_Type = 'Fan:OnOff' #force a difference kind of fan
        unitWaterToAirs[-1].Supply_Air_Fan_Name = unitHeatCool.Supply_Fan_Name
        unitWaterToAirs[-1].Heating_Coil_Object_Type = 'Coil:Heating:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Heating_Coil_Name = unitHeatCool.Cooling_Coil_Name + '_Heat'
        unitWaterToAirs[-1].Heating_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Cooling_Coil_Object_Type = 'Coil:Cooling:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Cooling_Coil_Name = unitHeatCool.Cooling_Coil_Name
        unitWaterToAirs[-1].Cooling_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Maximum_Cycling_Rate = '2.5'  #default value
        unitWaterToAirs[-1].Heat_Pump_Time_Constant = '60' #default value
        unitWaterToAirs[-1].Fraction_of_On_Cycle_Power_Use = '0.01' #default value
        unitWaterToAirs[-1].Heat_Pump_Fan_Delay_Time = '60' #default value
        unitWaterToAirs[-1].Supplemental_Heating_Coil_Object_Type = unitHeatCool.Heating_Coil_Object_Type
        unitWaterToAirs[-1].Supplemental_Heating_Coil_Name = unitHeatCool.Heating_Coil_Name
        unitWaterToAirs[-1].Maximum_Supply_Air_Temperature_from_Supplemental_Heater = unitHeatCool.Maximum_Supply_Air_Temperature
        unitWaterToAirs[-1].Maximum_Outdoor_Dry_Bulb_Temperature_for_Supplemental_Heater_Operation = '21.0' #default value
        unitWaterToAirs[-1].Outdoor_Dry_Bulb_Temperature_Sensor_Node_Name = ''
        unitWaterToAirs[-1].Fan_Placement = unitHeatCool.Fan_Placement
        unitWaterToAirs[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name = unitHeatCool.Supply_Air_Fan_Operating_Mode_Schedule_Name
        unitWaterToAirs[-1].Dehumidification_Control_Type = unitHeatCool.Dehumidification_Control_Type
        unitWaterToAirs[-1].Heat_Pump_Coil_Water_Flow_Mode = 'Cycling' #default
##        # if the original order is fan - heat coil - cool coil need to rearrange
##        # need to rearrange the nodes so that the order is fan - cool coil - heat coil - supplemental heat coil
##        # do this by swapping the node names for the heating and cooling coil
##        fan = theIdf.getobject('Fan:OnOff'.upper(),unitHeatCool.Supply_Fan_Name)
##        coolCoil = theIdf.getobject('Coil:Cooling:WaterToAirHeatPump:EquationFit'.upper(),unitWaterToAirs[-1].Cooling_Coil_Name)
##        heatCoil = theIdf.getobject('Coil:Heating:WaterToAirHeatPump:EquationFit'.upper(),unitWaterToAirs[-1].Heating_Coil_Name)
##        supHeatCoil = theIdf.getobject(unitHeatCool.Heating_Coil_Object_Type.upper(),unitHeatCool.Heating_Coil_Name)
##        oldFanInletNode = fan.Air_Inlet_Node_Name
##        fan.Air_Inlet_Node_Name = unitWaterToAirs[-1].Air_Inlet_Node_Name
##        fan.Air_Outlet_Node_Name = unitHeatCool.Name + '_fanOut'
##        coolCoil.Air_Inlet_Node_Name = unitHeatCool.Name + '_fanOut'
##        coolCoil.Air_Outlet_Node_Name = unitHeatCool.Name + '_coolCoilOut'
##        heatCoil.Air_Inlet_Node_Name = unitHeatCool.Name + '_coolCoilOut'
##        heatCoil.Air_Outlet_Node_Name = unitHeatCool.Name + '_heatCoilOut'
##        supHeatCoil.Air_Inlet_Node_Name = unitHeatCool.Name + '_heatCoilOut'
##        supHeatCoil.Air_Outlet_Node_Name = unitWaterToAirs[-1].Air_Outlet_Node_Name
    unitHeatCools[:] = []
    mapPTAC2Zone = associatePTACwithZone(theIdf)
    for PTAC in PTACs:
        theIdf.newidfobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper())
        unitWaterToAirs[-1].Name = PTAC.Name
        unitWaterToAirs[-1].Availability_Schedule_Name = PTAC.Availability_Schedule_Name
        unitWaterToAirs[-1].Air_Inlet_Node_Name = PTAC.Air_Inlet_Node_Name
        unitWaterToAirs[-1].Air_Outlet_Node_Name = PTAC.Air_Outlet_Node_Name
        unitWaterToAirs[-1].Supply_Air_Flow_Rate = PTAC.Cooling_Supply_Air_Flow_Rate
        unitWaterToAirs[-1].Controlling_Zone_or_Thermostat_Location = mapPTAC2Zone[PTAC.Name]
        unitWaterToAirs[-1].Supply_Air_Fan_Object_Type = 'Fan:OnOff' #force a difference kind of fan
        unitWaterToAirs[-1].Supply_Air_Fan_Name = PTAC.Supply_Air_Fan_Name
        unitWaterToAirs[-1].Heating_Coil_Object_Type = 'Coil:Heating:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Heating_Coil_Name = PTAC.Cooling_Coil_Name + '_Heat'
        unitWaterToAirs[-1].Heating_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Cooling_Coil_Object_Type = 'Coil:Cooling:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Cooling_Coil_Name = PTAC.Cooling_Coil_Name
        unitWaterToAirs[-1].Cooling_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Maximum_Cycling_Rate = '2.5'  #default value
        unitWaterToAirs[-1].Heat_Pump_Time_Constant = '60' #default value
        unitWaterToAirs[-1].Fraction_of_On_Cycle_Power_Use = '0.01' #default value
        unitWaterToAirs[-1].Heat_Pump_Fan_Delay_Time = '60' #default value
        unitWaterToAirs[-1].Supplemental_Heating_Coil_Object_Type = PTAC.Heating_Coil_Object_Type
        unitWaterToAirs[-1].Supplemental_Heating_Coil_Name = PTAC.Heating_Coil_Name
        unitWaterToAirs[-1].Maximum_Supply_Air_Temperature_from_Supplemental_Heater = 'autosize'
        unitWaterToAirs[-1].Maximum_Outdoor_Dry_Bulb_Temperature_for_Supplemental_Heater_Operation = '21.0' #default value
        unitWaterToAirs[-1].Outdoor_Dry_Bulb_Temperature_Sensor_Node_Name = ''
        unitWaterToAirs[-1].Fan_Placement = PTAC.Fan_Placement
        unitWaterToAirs[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name = PTAC.Supply_Air_Fan_Operating_Mode_Schedule_Name
        unitWaterToAirs[-1].Dehumidification_Control_Type = ''
        unitWaterToAirs[-1].Heat_Pump_Coil_Water_Flow_Mode = 'Cycling' #default
        for zoneEquipList in zoneEquipLists:
            if zoneEquipList.Zone_Equipment_2_Name == PTAC.Name:
                newZoneEquipList = theIdf.newidfobject('ZoneHVAC:EquipmentList'.upper())
                newZoneEquipList.Name = zoneEquipList.Name
                newZoneEquipList.Zone_Equipment_1_Object_Type = zoneEquipList.Zone_Equipment_1_Object_Type
                newZoneEquipList.Zone_Equipment_1_Name = zoneEquipList.Zone_Equipment_1_Name
                newZoneEquipList.Zone_Equipment_1_Cooling_Sequence = zoneEquipList.Zone_Equipment_1_Cooling_Sequence
                newZoneEquipList.Zone_Equipment_1_Heating_or_NoLoad_Sequence = zoneEquipList.Zone_Equipment_1_Heating_or_NoLoad_Sequence
                zoneEquipListToDelete = zoneEquipList
        theIdf.removeidfobject(zoneEquipListToDelete)
        for airTemUnCtrld in airTemUnCtrlds:
            airTemUnCtrld.Maximum_Air_Flow_Rate = 'autosize'
    PTACs[:] = []
    # CoilSystem:Cooling:DX
    #print coilSysDXs
    for coilSysDX in coilSysDXs:
        theIdf.newidfobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper())
        unitWaterToAirs[-1].Name = coilSysDX.Name + '_System'
        unitWaterToAirs[-1].Air_Inlet_Node_Name = coilSysDX.DX_Cooling_Coil_System_Inlet_Node_Name
        unitWaterToAirs[-1].Air_Outlet_Node_Name = coilSysDX.DX_Cooling_Coil_System_Outlet_Node_Name
        unitWaterToAirs[-1].Availability_Schedule_Name = coilSysDX.Availability_Schedule_Name
        unitWaterToAirs[-1].Supply_Air_Fan_Operating_Mode_Schedule_Name = coilSysDX.Availability_Schedule_Name
        unitWaterToAirs[-1].Heating_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Cooling_Convergence = '0.001' #default value
        unitWaterToAirs[-1].Maximum_Cycling_Rate = '2.5'  #default value
        unitWaterToAirs[-1].Heat_Pump_Time_Constant = '60' #default value
        unitWaterToAirs[-1].Fraction_of_On_Cycle_Power_Use = '0.01' #default value
        unitWaterToAirs[-1].Heat_Pump_Fan_Delay_Time = '60' #default value
        unitWaterToAirs[-1].Maximum_Outdoor_Dry_Bulb_Temperature_for_Supplemental_Heater_Operation = '21.0' #default value
        curCoolCoil = theIdf.getobject('Coil:Cooling:DX:TwoSpeed'.upper(),coilSysDX.Cooling_Coil_Name)
        unitWaterToAirs[-1].Cooling_Coil_Object_Type = 'Coil:Cooling:WaterToAirHeatPump:EquationFit'
        unitWaterToAirs[-1].Cooling_Coil_Name = curCoolCoil.Name
        unitWaterToAirs[-1].Supply_Air_Flow_Rate = curCoolCoil.High_Speed_Rated_Air_Flow_Rate
        unitWaterToAirs[-1].Maximum_Supply_Air_Temperature_from_Supplemental_Heater = 'autosize'
        unitWaterToAirs[-1].Outdoor_Dry_Bulb_Temperature_Sensor_Node_Name = ''
        unitWaterToAirs[-1].Fan_Placement = 'BlowThrough'
        unitWaterToAirs[-1].Dehumidification_Control_Type = 'None'
        unitWaterToAirs[-1].Heat_Pump_Coil_Water_Flow_Mode = 'Cycling' #default
        #remove extra setpoint manager
        for setManMixAir in setManMixAirs:
            if setManMixAir.Setpoint_Node_or_NodeList_Name == coilSysDX.DX_Cooling_Coil_System_Inlet_Node_Name:
                theIdf.removeidfobject(setManMixAir)
        # find the zone that is associated with the system
        for k,v in zoneToSys.iteritems():
            if v in coilSysDX.Name:
                unitWaterToAirs[-1].Controlling_Zone_or_Thermostat_Location = k
        for branch in branches:
            fldVals = [branch[fld] for fld in branch.fieldnames]
            if coilSysDX.Name in fldVals:
                for i,fldVal in enumerate(fldVals):
                    if 'Fan:' in fldVal:
                        unitWaterToAirs[-1].Supply_Air_Fan_Object_Type = 'Fan:OnOff'
                        unitWaterToAirs[-1].Supply_Air_Fan_Name = fldVals[i + 1]
                    if  fldVal == 'Coil:Heating:Gas':
                        unitWaterToAirs[-1].Heating_Coil_Object_Type = 'Coil:Heating:WaterToAirHeatPump:EquationFit'
                        unitWaterToAirs[-1].Heating_Coil_Name = curCoolCoil.Name + '_Heat'
                        unitWaterToAirs[-1].Supplemental_Heating_Coil_Object_Type = fldVal
                        unitWaterToAirs[-1].Supplemental_Heating_Coil_Name = fldVals[i + 1]
                    elif  fldVal == 'Coil:Heating:Water':
                        unitWaterToAirs[-1].Heating_Coil_Object_Type = 'Coil:Heating:WaterToAirHeatPump:EquationFit'
                        unitWaterToAirs[-1].Heating_Coil_Name = curCoolCoil.Name + '_Heat'
                        unitWaterToAirs[-1].Supplemental_Heating_Coil_Object_Type = fldVal
                        unitWaterToAirs[-1].Supplemental_Heating_Coil_Name = fldVals[i + 1]
                newBranch = theIdf.newidfobject('BRANCH'.upper())
                newBranch.Name = branch.Name
                newBranch.Maximum_Flow_Rate = branch.Maximum_Flow_Rate
                newBranch.Pressure_Drop_Curve_Name = branch.Pressure_Drop_Curve_Name
                newBranch.Component_1_Object_Type = branch.Component_1_Object_Type
                newBranch.Component_1_Name = branch.Component_1_Name
                newBranch.Component_1_Inlet_Node_Name = branch.Component_1_Inlet_Node_Name
                newBranch.Component_1_Outlet_Node_Name = branch.Component_1_Outlet_Node_Name
                newBranch.Component_1_Branch_Control_Type = branch.Component_1_Branch_Control_Type
                newBranch.Component_2_Object_Type = 'AirLoopHVAC:UnitaryHeatPump:WaterToAir'
                newBranch.Component_2_Name = unitWaterToAirs[-1].Name
                newBranch.Component_2_Inlet_Node_Name = branch.Component_1_Outlet_Node_Name
                newBranch.Component_2_Outlet_Node_Name = unitWaterToAirs[-1].Air_Outlet_Node_Name
                newBranch.Component_2_Branch_Control_Type = 'Active'
                unitWaterToAirs[-1].Air_Inlet_Node_Name = branch.Component_1_Outlet_Node_Name
                for setManMixAir in setManMixAirs:
                    if setManMixAir.Reference_Setpoint_Node_Name == unitWaterToAirs[-1].Air_Outlet_Node_Name:
                        if 'IndEvapCool' not in setManMixAir.Name:
                            setManMixAir.Setpoint_Node_or_NodeList_Name = setManMixAir.Fan_Inlet_Node_Name
                branchToDelete = branch
        theIdf.removeidfobject(branchToDelete)
        wahpClNms = [w.Name for w in wahpCls]
        wahpHtNms = [w.Name for w in wahpHts]
        for coolDX2 in coolDX2s:
            if coolDX2.Name not in wahpClNms:
                theIdf.newidfobject('Coil:Cooling:WaterToAirHeatPump:EquationFit'.upper())
                wahpCls[-1].Name = coolDX2.Name
                wahpCls[-1].Water_Inlet_Node_Name = coolDX2.Name + '_CoolWaterInlet'
                wahpCls[-1].Water_Outlet_Node_Name = coolDX2.Name + '_CoolWaterOutlet'
                wahpCls[-1].Air_Inlet_Node_Name = coolDX2.Air_Inlet_Node_Name
                wahpCls[-1].Air_Outlet_Node_Name = coolDX2.Air_Outlet_Node_Name + '_between'
            if coolDX2.Name + '_Heat' not in wahpHtNms:
                theIdf.newidfobject('Coil:Heating:WaterToAirHeatPump:EquationFit'.upper())
                wahpHts[-1].Name = coolDX2.Name + '_Heat'
                wahpHts[-1].Water_Inlet_Node_Name = coolDX2.Name + '_HeatWaterInlet'
                wahpHts[-1].Water_Outlet_Node_Name = coolDX2.Name + '_HeatWaterOutlet'
                wahpHts[-1].Air_Inlet_Node_Name = coolDX2.Air_Outlet_Node_Name + '_between'
                wahpHts[-1].Air_Outlet_Node_Name = coolDX2.Air_Outlet_Node_Name
        #delete some EMS sensor that was attached to the coilSysDX
        emsSensorNamesToDelete = []
        for emsSensor in emsSensors:
            if emsSensor.OutputVariable_or_OutputMeter_Index_Key_Name.lower() == coilSysDX.Name.lower():
                emsSensorNamesToDelete.append(emsSensor.Name)
        for sensName in emsSensorNamesToDelete:
            delObject(theIdf,'EnergyManagementSystem:Sensor',sensName)
    coilSysDXs[:] = []
    #remove all coils previously replaced
    coolDX1s[:] = []
    coolDX1s[:] = []
    coolDX2s[:] = []
    heatDX1s[:] = [] #added as fix on March 4 2015
    for wahpCl in wahpCls:
        wahpCl.Rated_Air_Flow_Rate = 'autosize'
        wahpCl.Rated_Water_Flow_Rate = 'autosize'
        wahpCl.Gross_Rated_Total_Cooling_Capacity = 'autosize'
        wahpCl.Gross_Rated_Sensible_Cooling_Capacity = 'autosize'
        wahpCl.Gross_Rated_Cooling_COP = '7.31' #see analysis is report
        #curves from EnergyPlus example file: HeatPumpWaterToAirEquationFit.idf
        wahpCl.Total_Cooling_Capacity_Coefficient_1 = '-0.68126221'
        wahpCl.Total_Cooling_Capacity_Coefficient_2 = '1.99529297'
        wahpCl.Total_Cooling_Capacity_Coefficient_3 = '-0.93611888'
        wahpCl.Total_Cooling_Capacity_Coefficient_4 = '0.02081177'
        wahpCl.Total_Cooling_Capacity_Coefficient_5 = '0.008438868'
        wahpCl.Sensible_Cooling_Capacity_Coefficient_1 = '2.24209455'
        wahpCl.Sensible_Cooling_Capacity_Coefficient_2 = '7.28913391'
        wahpCl.Sensible_Cooling_Capacity_Coefficient_3 = '-9.06079896'
        wahpCl.Sensible_Cooling_Capacity_Coefficient_4 = '-0.36729404'
        wahpCl.Sensible_Cooling_Capacity_Coefficient_5 = '0.218826161'
        wahpCl.Sensible_Cooling_Capacity_Coefficient_6 = '0.00901534'
        wahpCl.Cooling_Power_Consumption_Coefficient_1 = '-3.20456384'
        wahpCl.Cooling_Power_Consumption_Coefficient_2 = '0.47656454'
        wahpCl.Cooling_Power_Consumption_Coefficient_3 = '3.16734236'
        wahpCl.Cooling_Power_Consumption_Coefficient_4 = '0.10244637'
        wahpCl.Cooling_Power_Consumption_Coefficient_5 = '-0.038132556'
        wahpCl.Nominal_Time_for_Condensate_Removal_to_Begin = '0'
        wahpCl.Ratio_of_Initial_Moisture_Evaporation_Rate_and_Steady_State_Latent_Capacity = '0'
    for wahpHt in wahpHts:
        wahpHt.Rated_Air_Flow_Rate = 'autosize'
        wahpHt.Rated_Water_Flow_Rate = 'autosize'
        wahpHt.Gross_Rated_Heating_Capacity = 'autosize'
        wahpHt.Gross_Rated_Heating_COP = '5.13' #see analysis in report
        #curves from EnergyPlus example file: HeatPumpWaterToAirEquationFit.idf
        wahpHt.Heating_Capacity_Coefficient_1 = '-5.50102734'
        wahpHt.Heating_Capacity_Coefficient_2 = '-0.96688754'
        wahpHt.Heating_Capacity_Coefficient_3 = '7.70755007'
        wahpHt.Heating_Capacity_Coefficient_4 = '0.031928881'
        wahpHt.Heating_Capacity_Coefficient_5 = '0.028112522'
        wahpHt.Heating_Power_Consumption_Coefficient_1 = '-7.47517858'
        wahpHt.Heating_Power_Consumption_Coefficient_2 = '6.40876653'
        wahpHt.Heating_Power_Consumption_Coefficient_3 = '1.99711665'
        wahpHt.Heating_Power_Consumption_Coefficient_4 = '-0.050682973'
        wahpHt.Heating_Power_Consumption_Coefficient_5 = '0.011385145'
    for unitWaterToAir in unitWaterToAirs:
        # if the original order is fan - heat coil - cool coil need to rearrange
        # need to rearrange the nodes so that the order is fan - cool coil - heat coil - supplemental heat coil
        # do this by swapping the node names for the heating and cooling coil
        fan = theIdf.getobject('Fan:OnOff'.upper(),unitWaterToAir.Supply_Air_Fan_Name)
        if fan == None:
            fan = theIdf.getobject('Fan:ConstantVolume'.upper(),unitWaterToAir.Supply_Air_Fan_Name)
        coolCoil = theIdf.getobject('Coil:Cooling:WaterToAirHeatPump:EquationFit'.upper(),unitWaterToAir.Cooling_Coil_Name)
        heatCoil = theIdf.getobject('Coil:Heating:WaterToAirHeatPump:EquationFit'.upper(),unitWaterToAir.Heating_Coil_Name)
        supHeatCoil = theIdf.getobject(unitWaterToAir.Supplemental_Heating_Coil_Object_Type.upper(),unitWaterToAir.Supplemental_Heating_Coil_Name)
        oldFanInletNode = fan.Air_Inlet_Node_Name
        fan.Air_Inlet_Node_Name = unitWaterToAir.Air_Inlet_Node_Name
        fan.Air_Outlet_Node_Name = unitWaterToAir.Name + '_fanOut'
        coolCoil.Air_Inlet_Node_Name = unitWaterToAir.Name + '_fanOut'
        coolCoil.Air_Outlet_Node_Name = unitWaterToAir.Name + '_coolCoilOut'
        heatCoil.Air_Inlet_Node_Name = unitWaterToAir.Name + '_coolCoilOut'
        heatCoil.Air_Outlet_Node_Name = unitWaterToAir.Name + '_heatCoilOut'
        supHeatCoil.Air_Inlet_Node_Name = unitWaterToAir.Name + '_heatCoilOut'
        supHeatCoil.Air_Outlet_Node_Name = unitWaterToAir.Air_Outlet_Node_Name
        #while we are at it remove the setpoint node name for the supplemental heat coil - this avoids a warning message since it is unused
        if 'Water' not in supHeatCoil.key:
            supHeatCoil.Temperature_Setpoint_Node_Name = ''
        #fix the setpointmanager:mixed air reference that was messed up
        for setManMixAir in setManMixAirs:
            if setManMixAir.Reference_Setpoint_Node_Name == unitWaterToAir.Air_Outlet_Node_Name:
                if 'IndEvapCool' not in setManMixAir.Name:
                    setManMixAir.Fan_Outlet_Node_Name = fan.Air_Outlet_Node_Name
                    setManMixAir.Setpoint_Node_or_NodeList_Name = fan.Air_Inlet_Node_Name
            if 'IndEvapCool' in setManMixAir.Name:
                    setManMixAir.Fan_Outlet_Node_Name = fan.Air_Outlet_Node_Name
                ##print "setManMixAir1: ", setManMixAir.Name,  setManMixAir.Setpoint_Node_or_NodeList_Name
    groundTemps = {
            'Albuquerque':[9.9,8.1,7.7,8.2,10.9,13.8,16.4,18.2,18.7,17.6,15.4,12.6],
            'Salem':[8.8,7.7,7.4,7.8,9.5,11.4,13.1,14.2,14.5,13.9,12.4,10.6],
            'Memphis':[16.1,13.6,12.1,11.6,12.5,14.6,17.1,19.6,21.2,21.6,20.7,18.7],
            'El_Paso':[14.8,13.2,12.9,13.4,15.7,18.3,20.6,22.3,22.7,21.7,19.7,17.2],
            'Houston':[17.6,16.4,16.1,16.5,18.4,20.4,22.3,23.6,23.9,23.2,21.5,19.6],
            'Burlington':[6.4,3.1,1.1,0.5,1.7,4.4,7.7,11,13.2,13.7,12.4,9.8],
            'Vancouver':[6.5,7.2,8.4,9.5,11.6,12.6,12.9,12.3,11,9.3,7.8,6.8],
            'Riyadh':[25.6,23,21.5,21,21.9,24,26.6,29.2,30.9,31.3,30.3,28.3],
            'Fairbanks':[-8.7,-11.7,-12.3,-11.5,-7,-2.2,2.2,5.2,6,4.2,0.4,-4.2],
            'Phoenix':[17.8,17.5,18.4,19.7,23,25.5,27.1,27.5,26.5,24.4,21.8,19.4],
            'San_Francisco':[12,11.4,11.2,11.4,12.3,13.3,14.2,14.8,14.9,14.6,13.8,12.9],
            'Miami':[23.2,22.6,22.5,22.7,23.5,24.5,25.4,26,26.1,25.8,25,24.1],
            'Boise':[6.5,4.5,4,4.6,7.6,10.9,13.9,15.9,16.4,15.2,12.7,9.5],
            'Chicago':[5.8,3.7,3.3,3.9,7,10.4,13.5,15.6,16.1,14.9,12.2,8.9],
            'Baltimore':[9,7.2,6.8,7.3,10.1,13.2,15.9,17.9,18.3,17.2,14.8,11.9],
            'Duluth':[2.3,-1.3,-3.5,-4.2,-2.9,0.1,3.8,7.4,9.8,10.4,9,6.1],
            'Helena':[0.9,0.5,1.6,3.3,7.4,10.6,12.6,13.1,11.8,9.3,5.9,2.9]
            }
    if cityCode in groundTemps.keys():
        gt = groundTemps[cityCode] #look up based on the city
        siteGrndTempDps = theIdf.idfobjects["Site:GroundTemperature:Deep".upper()]
        siteGrndTempDps[:] = [] #get rid of existing objects if any exist
        theIdf.newidfobject('Site:GroundTemperature:Deep'.upper())
        siteGrndTempDps[-1].January_Deep_Ground_Temperature = gt[0]
        siteGrndTempDps[-1].February_Deep_Ground_Temperature = gt[1]
        siteGrndTempDps[-1].March_Deep_Ground_Temperature = gt[2]
        siteGrndTempDps[-1].April_Deep_Ground_Temperature = gt[3]
        siteGrndTempDps[-1].May_Deep_Ground_Temperature = gt[4]
        siteGrndTempDps[-1].June_Deep_Ground_Temperature = gt[5]
        siteGrndTempDps[-1].July_Deep_Ground_Temperature = gt[6]
        siteGrndTempDps[-1].August_Deep_Ground_Temperature = gt[7]
        siteGrndTempDps[-1].September_Deep_Ground_Temperature = gt[8]
        siteGrndTempDps[-1].October_Deep_Ground_Temperature = gt[9]
        siteGrndTempDps[-1].November_Deep_Ground_Temperature = gt[10]
        siteGrndTempDps[-1].December_Deep_Ground_Temperature = gt[11]
    # work on ground heat exchanger
    # The inputs and coeffients are from C:\EnergyPlusV8-1-0-009\ExampleFiles\HeatPumpWaterToAirEquationFit.idf
    ghxVert = theIdf.newidfobject('GroundHeatExchanger:Vertical'.upper())
    ghxVert.Name = 'Vertical Ground Heat Exchanger'
    ghxVert.Inlet_Node_Name = 'GHE Inlet Node'
    ghxVert.Outlet_Node_Name = 'GHE Outlet Node'
    ghxVert.Design_Flow_Rate = 0.0099
    ghxVert.Number_of_Bore_Holes = 100000
    ghxVert.Bore_Hole_Length = 76.2
    ghxVert.Bore_Hole_Radius = '.635080E-01'
    ghxVert.Ground_Thermal_Conductivity = '.692626E+00'
    ghxVert.Ground_Thermal_Heat_Capacity = '.234700E+07'
    ghxVert.Ground_Temperature = 13.375
    ghxVert.Design_Flow_Rate = 0.002
    ghxVert.Grout_Thermal_Conductivity = '.692626E+00'
    ghxVert.Pipe_Thermal_Conductivity = '.391312E+00'
    ghxVert.Pipe_Out_Diameter = '2.66667E-02'
    ghxVert.U_Tube_Distance= '2.53977E-02'
    ghxVert.Pipe_Thickness = '2.41285E-03'
    ghxVert.Maximum_Length_of_Simulation = 2
    ghxVert.G_Function_Reference_Ratio = '0.0005'
    ghxVert.Number_of_Data_Pairs_of_the_G_Function = 35
    ghxVert.G_Function_Ln_T_Ts_Value_1 =    -15.2996
    ghxVert.G_Function_G_Value_1 =            -0.348322
    ghxVert.G_Function_Ln_T_Ts_Value_2 =    -14.201
    ghxVert.G_Function_G_Value_2 =             0.022208
    ghxVert.G_Function_Ln_T_Ts_Value_3 =    -13.2202
    ghxVert.G_Function_G_Value_3 =             0.412345
    ghxVert.G_Function_Ln_T_Ts_Value_4 =    -12.2086
    ghxVert.G_Function_G_Value_4 =             0.867498
    ghxVert.G_Function_Ln_T_Ts_Value_5 =    -11.1888
    ghxVert.G_Function_G_Value_5 =             1.357839
    ghxVert.G_Function_Ln_T_Ts_Value_6 =    -10.1816
    ghxVert.G_Function_G_Value_6 =             1.852024
    ghxVert.G_Function_Ln_T_Ts_Value_7 =     -9.1815
    ghxVert.G_Function_G_Value_7 =             2.345656
    ghxVert.G_Function_Ln_T_Ts_Value_8 =     -8.6809
    ghxVert.G_Function_G_Value_8 =             2.593958
    ghxVert.G_Function_Ln_T_Ts_Value_9 =     -8.5
    ghxVert.G_Function_G_Value_9 =             2.679
    ghxVert.G_Function_Ln_T_Ts_Value_10 =    -7.8
    ghxVert.G_Function_G_Value_10 =            3.023
    ghxVert.G_Function_Ln_T_Ts_Value_11 =    -7.2
    ghxVert.G_Function_G_Value_11 =            3.32
    ghxVert.G_Function_Ln_T_Ts_Value_12 =    -6.5
    ghxVert.G_Function_G_Value_12 =            3.681
    ghxVert.G_Function_Ln_T_Ts_Value_13 =    -5.9
    ghxVert.G_Function_G_Value_13 =            4.071
    ghxVert.G_Function_Ln_T_Ts_Value_14 =    -5.2
    ghxVert.G_Function_G_Value_14 =            4.828
    ghxVert.G_Function_Ln_T_Ts_Value_15 =    -4.5
    ghxVert.G_Function_G_Value_15 =            6.253
    ghxVert.G_Function_Ln_T_Ts_Value_16 =    -3.963
    ghxVert.G_Function_G_Value_16 =            7.894
    ghxVert.G_Function_Ln_T_Ts_Value_17 =    -3.27
    ghxVert.G_Function_G_Value_17 =           11.82
    ghxVert.G_Function_Ln_T_Ts_Value_18 =    -2.864
    ghxVert.G_Function_G_Value_18 =           15.117
    ghxVert.G_Function_Ln_T_Ts_Value_19 =    -2.577
    ghxVert.G_Function_G_Value_19 =           18.006
    ghxVert.G_Function_Ln_T_Ts_Value_20 =    -2.171
    ghxVert.G_Function_G_Value_20 =           22.887
    ghxVert.G_Function_Ln_T_Ts_Value_21 =    -1.884
    ghxVert.G_Function_G_Value_21 =           26.924
    ghxVert.G_Function_Ln_T_Ts_Value_22 =    -1.191
    ghxVert.G_Function_G_Value_22 =           38.004
    ghxVert.G_Function_Ln_T_Ts_Value_23 =    -0.497
    ghxVert.G_Function_G_Value_23 =           49.919
    ghxVert.G_Function_Ln_T_Ts_Value_24 =    -0.274
    ghxVert.G_Function_G_Value_24 =           53.407
    ghxVert.G_Function_Ln_T_Ts_Value_25 =    -0.051
    ghxVert.G_Function_G_Value_25 =           56.632
    ghxVert.G_Function_Ln_T_Ts_Value_26 =     0.196
    ghxVert.G_Function_G_Value_26 =           59.825
    ghxVert.G_Function_Ln_T_Ts_Value_27 =     0.419
    ghxVert.G_Function_G_Value_27 =           62.349
    ghxVert.G_Function_Ln_T_Ts_Value_28 =     0.642
    ghxVert.G_Function_G_Value_28 =           64.524
    ghxVert.G_Function_Ln_T_Ts_Value_29 =     0.873
    ghxVert.G_Function_G_Value_29 =           66.412
    ghxVert.G_Function_Ln_T_Ts_Value_30 =     1.112
    ghxVert.G_Function_G_Value_30 =           67.993
    ghxVert.G_Function_Ln_T_Ts_Value_31 =     1.335
    ghxVert.G_Function_G_Value_31 =           69.162
    ghxVert.G_Function_Ln_T_Ts_Value_32 =     1.679
    ghxVert.G_Function_G_Value_32 =           70.476
    ghxVert.G_Function_Ln_T_Ts_Value_33 =     2.028
    ghxVert.G_Function_G_Value_33 =           71.361
    ghxVert.G_Function_Ln_T_Ts_Value_34 =     2.275
    ghxVert.G_Function_G_Value_34 =           71.79
    ghxVert.G_Function_Ln_T_Ts_Value_35 =     3.003
    ghxVert.G_Function_G_Value_35 =           72.511
    # The inputs and coeffients are from C:\EnergyPlusV8-1-0-009\ExampleFiles\HeatPumpWaterToAirEquationFit.idf
    setManGrnds = theIdf.idfobjects["SetpointManager:FollowGroundTemperature".upper()]
    theIdf.newidfobject('SetpointManager:FollowGroundTemperature'.upper())
    setManGrnds[-1].Name = 'MyCondenserControl'
    setManGrnds[-1].Control_Variable = 'Temperature'
    setManGrnds[-1].Reference_Ground_Temperature_Object_Type = 'Site:GroundTemperature:Deep'
    setManGrnds[-1].Offset_Temperature_Difference = 0
    setManGrnds[-1].Maximum_Setpoint_Temperature = 80
    setManGrnds[-1].Minimum_Setpoint_Temperature = 10
    setManGrnds[-1].Setpoint_Node_or_NodeList_Name = 'Condenser Loop Cond_Supply Outlet'
    #now create the condenser loop for the building
    loopname = "Condenser Loop"
    if bldgCodesUnitDX[bldgCode] != 'AirLoopHVAC:UnitaryHeatPump:WaterToAir': #exclude buildings that already have water to air heat pumps (large apartment)
        sloop = ['Cond Supply In Branch', ['Cond Supply GHE Branch', 'Cond Supply Bypass Branch'], 'Cond Supply Out Branch'] # supply side
        demBranchCool = [hp.Name + '_Branch' for hp in wahpCls]
        demBranchHeat = [hp.Name + '_Branch' for hp in wahpHts]
        demBranchAll = []
        demBranchAll.extend(demBranchCool)
        demBranchAll.extend(demBranchHeat)
        demBranchAll.append('Cond Dem Bypass Branch')
        #print "demBranchAll: ", demBranchAll
        dloop = ['Cond Dem In Branch', demBranchAll, 'Cond Dem Out Branch'] # demand side
        condloop = hvacbuilder.makecondenserloop(theIdf, loopname, sloop, dloop)
        #
        # as of Eppy r0.464a released 2015-01-13 this problem seems to be fixed so the workaroundis no longer necessary
        #
        #found a bug with hvacbuilder.makecondenserloop where it does not put the names of the entering or exiting
        #branches in the BRANCHLIST object. This was posted to Eppy github as issue #21
        #until it is fixed the code below is a workaround
        # brLstCondLoopSup = theIdf.getobject('BRANCHLIST', 'Condenser Loop Cond_Supply Branchs')
        # prependFieldValue(brLstCondLoopSup,"Cond Supply In Branch")
        # appendFieldValue(brLstCondLoopSup,"Cond Supply Out Branch")
        # brLstCondLoopDem = theIdf.getobject('BRANCHLIST', 'Condenser Loop Condenser Demand Branchs')
        # prependFieldValue(brLstCondLoopDem,"Cond Dem In Branch")
        # appendFieldValue(brLstCondLoopDem,"Cond Dem Out Branch")
        #end of workaround
        loopObj = theIdf.getobject('CONDENSERLOOP', 'Condenser Loop')
        loopObj.Condenser_Equipment_Operation_Scheme_Name = 'Ground Loop Operation'
        loopObj.Condenser_Loop_Temperature_Setpoint_Node_Name = 'Condenser Loop Cond_Supply Outlet'
        loopObj.Maximum_Loop_Temperature = 80
        loopObj.Minimum_Loop_Temperature = 10
        loopObj.Maximum_Loop_Flow_Rate = 'autocalculate'
        loopObj.Minimum_Loop_Flow_Rate = 0
        loopObj.Condenser_Loop_Volume = 'autocalculate'
        #put ground loop heat exchanger on one supply branch
        listForNewBranch = [ghxVert,]
        GHEbranch = theIdf.getobject('BRANCH', 'Cond Supply GHE Branch') # args are (key, name)
        newGHEbranch = hvacbuilder.replacebranch(theIdf, condloop, GHEbranch, listForNewBranch, fluid='Water')
        #get rid of dangling pipes (this should be done by the replacebranch call but does not seem to work
        pipeCools = [hp.Name + '_Branch_pipe' for hp in wahpCls]
        pipeHeats = [hp.Name + '_Branch_pipe' for hp in wahpHts]
        pipeAlls = ['Cond Supply GHE Branch_pipe','Cond Supply In Branch_pipe',]
        pipeAlls.extend(pipeCools)
        pipeAlls.extend(pipeHeats)
        for pipeAll in pipeAlls:
            oldPipe = theIdf.getobject('PIPE:ADIABATIC', pipeAll)
            theIdf.removeidfobject(oldPipe)
        #put pump on supply inlet branch
        SupInletBranch = theIdf.getobject('BRANCH', 'Cond Supply In Branch')
        condPump = theIdf.newidfobject('Pump:ConstantSpeed'.upper(),'Cond Circ Pump')
        condPump.Inlet_Node_Name = 'Cond Circ Pump Inlet Node'
        condPump.Outlet_Node_Name = 'Cond Circ Pump Outlet Node'
        condPump.Rated_Flow_Rate = 'autosize'
        condPump.Rated_Pump_Head = 50000
        condPump.Rated_Power_Consumption = 'autosize'
        condPump.Motor_Efficiency = 0.87
        condPump.Fraction_of_Motor_Inefficiencies_to_Fluid_Stream = 0.0
        condPump.Pump_Control_Type = 'CONTINUOUS'
        listForInBranch = [condPump,]
        newInBranch = hvacbuilder.replacebranch(theIdf, condloop, SupInletBranch, listForInBranch, fluid='Water')
        #need a list for each coil since the replacebranch routine expects a list of components
        listsForCoils = [[hp,] for hp in wahpCls]
        listsForCoils.extend([[hp,] for hp in wahpHts])
        #print "listsForCoils: ", listsForCoils
        for listsForCoil in listsForCoils:
            coilBranch = theIdf.getobject('BRANCH',listsForCoil[0].Name + '_Branch')
            newCoilBranch = hvacbuilder.replacebranch(theIdf, condloop, coilBranch, listsForCoil, fluid='Water')
    else: #buildings that already have water to air heat pumps (large apartment)
        pltLp = theIdf.getobject("PlantLoop".upper(),'Single Water Plant Loop')
        condLp = theIdf.newidfobject('CONDENSERLOOP'.upper(),'Condenser Loop')
        condLp.Fluid_Type = 'Water'
        condLp.User_Defined_Fluid_Type = 0
        condLp.Condenser_Equipment_Operation_Scheme_Name = 'Ground Loop Operation'
        condLp.Condenser_Loop_Temperature_Setpoint_Node_Name = pltLp.Loop_Temperature_Setpoint_Node_Name
        condLp.Maximum_Loop_Temperature = 80
        condLp.Minimum_Loop_Temperature = 10
        condLp.Maximum_Loop_Flow_Rate = 'autocalculate'
        condLp.Minimum_Loop_Flow_Rate = 0
        condLp.Condenser_Loop_Volume = 'autocalculate'
        condLp.Condenser_Side_Inlet_Node_Name = pltLp.Plant_Side_Inlet_Node_Name
        condLp.Condenser_Side_Outlet_Node_Name = pltLp.Plant_Side_Outlet_Node_Name
        condLp.Condenser_Side_Branch_List_Name = pltLp.Plant_Side_Branch_List_Name
        condLp.Condenser_Side_Connector_List_Name = pltLp.Plant_Side_Connector_List_Name
        condLp.Demand_Side_Inlet_Node_Name = pltLp.Demand_Side_Inlet_Node_Name
        condLp.Demand_Side_Outlet_Node_Name = pltLp.Demand_Side_Outlet_Node_Name
        condLp.Condenser_Demand_Side_Branch_List_Name = pltLp.Demand_Side_Branch_List_Name
        condLp.Condenser_Demand_Side_Connector_List_Name = pltLp.Demand_Side_Connector_List_Name
        condLp.Load_Distribution_Scheme = 'Sequential'
        condLp.Pressure_Simulation_Type = 'None'
        theIdf.removeidfobject(pltLp)
        brLstCondLoopSup = theIdf.getobject('BRANCHLIST', condLp.Condenser_Side_Branch_List_Name)
        towerBranch = theIdf.getobject('BRANCH', brLstCondLoopSup.Branch_2_Name)
        towerBranch.Component_1_Object_Type = 'GROUNDHEATEXCHANGER:VERTICAL'
        towerBranch.Component_1_Name = 'Vertical Ground Heat Exchanger'
        towerBranch.Component_1_Inlet_Node_Name = 'GHE Inlet Node'
        towerBranch.Component_1_Outlet_Node_Name = 'GHE Outlet Node'
        evapTwrs = theIdf.idfobjects['EvaporativeFluidCooler:SingleSpeed'.upper()]
        # delete associated SetpointManager:Scheduled
        setPtManSchds = theIdf.idfobjects["SetpointManager:Scheduled".upper()]
        for setPtManSchd in setPtManSchds:
            if setPtManSchd.Setpoint_Node_or_NodeList_Name == evapTwrs[0].Water_Outlet_Node_Name:
                theIdf.removeidfobject(setPtManSchd)
        # delete associated PlantEquipmentList
        pltEquipLsts = theIdf.idfobjects["PlantEquipmentList".upper()]
        for pltEquipLst in pltEquipLsts:
            if pltEquipLst.Equipment_1_Name.lower() == evapTwrs[0].Name.lower():
                theIdf.removeidfobject(pltEquipLst)
        # delete associated SetpointManager:Scheduled:DualSetpoint
        setPtManDuals = theIdf.idfobjects["SetpointManager:Scheduled:DualSetpoint".upper()]
        for setPtManDual in setPtManDuals:
            if setPtManDual.Setpoint_Node_or_NodeList_Name.lower() == evapTwrs[0].Water_Outlet_Node_Name.lower():
                theIdf.removeidfobject(setPtManDual)
        theIdf.removeidfobject(evapTwrs[0])
        setManGrnds[-1].Setpoint_Node_or_NodeList_Name = condLp.Condenser_Side_Outlet_Node_Name
    condEqOpSchm = theIdf.newidfobject('CondenserEquipmentOperationSchemes'.upper(),'Ground Loop Operation')
    condEqOpSchm.Control_Scheme_1_Object_Type = 'PlantEquipmentOperation:Uncontrolled'
    condEqOpSchm.Control_Scheme_1_Name = 'Year Round Ground Loop Operation'
    condEqOpSchm.Control_Scheme_1_Schedule_Name  = 'qqAlways_1'
    plntEqOpUnc = theIdf.newidfobject('PlantEquipmentOperation:Uncontrolled'.upper(),'Year Round Ground Loop Operation')
    plntEqOpUnc.Equipment_List_Name = 'All Ground HXs'
    condEqLst = theIdf.newidfobject('CondenserEquipmentList'.upper(),'All Ground HXs')
    condEqLst.Equipment_1_Object_Type = 'GroundHeatExchanger:Vertical'
    condEqLst.Equipment_1_Name = 'Vertical Ground Heat Exchanger'
    #need sizing object for loop
    condSiz = theIdf.newidfobject('Sizing:Plant'.upper())
    condSiz.Plant_or_Condenser_Loop_Name = 'Condenser Loop'
    condSiz.Loop_Type = 'Condenser'
    condSiz.Design_Loop_Exit_Temperature = 50
    condSiz.Loop_Design_Temperature_Difference = 5.0
    addAlways1(theIdf)
    for sizSystem in sizSystems:
        if sizSystem.Central_Heating_Design_Supply_Air_Temperature < 40.0:
            sizSystem.Central_Heating_Design_Supply_Air_Temperature = 40.0
    theIdf.saveas(newFileName)

def measHCE15_Chlr(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HCE15',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    chEIRs = theIdf.idfobjects["Chiller:Electric:EIR".upper()]
    chRefEIRs = theIdf.idfobjects["Chiller:Electric:ReformulatedEIR".upper()]
    curveBiquads = theIdf.idfobjects["Curve:Biquadratic".upper()]
    curveQuads = theIdf.idfobjects["Curve:Quadratic".upper()]
    # for air cooled just change the COP and EIRPLR curve
    for chEIR in chEIRs:
        if chEIR.Condenser_Type == 'AIRCOOLED':
            #chEIR.Reference_Capacity = 'autosize'
            chEIR.Reference_COP = 3.53
            curveName = chEIR.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Name
            for curveQuad in curveQuads:
                if curveQuad.Name == curveName:
                    curveQuad.Coefficient1_Constant = 0.0705
                    curveQuad.Coefficient2_x =        0.4277
                    curveQuad.Coefficient3_x2 =       0.5008
    # for water cooled actually need to substitute the ReformEIRChiller Carrier 19XR 1143kW/6.57COP/VSD chiller and curves with one curve modified
    addCurves = False
    for chRefEIR in chRefEIRs:
        #chRefEIR.Reference_Capacity = 'autosize'
        chRefEIR.Reference_COP = 7.35
        #chRefEIR.Reference_Leaving_Chilled_Water_Temperature = 10.00
        #chRefEIR.Reference_Leaving_Condenser_Water_Temperature = 32.79
        #chRefEIR.Reference_Chilled_Water_Flow_Rate = 0.02593
        #chRefEIR.Reference_Condenser_Water_Flow_Rate = 0.05142
        chRefEIR.Cooling_Capacity_Function_of_Temperature_Curve_Name = 'qqReform19XRCAPFT'
        chRefEIR.Electric_Input_to_Cooling_Output_Ratio_Function_of_Temperature_Curve_Name = 'qqReform19XREIRFT'
        chRefEIR.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Name = 'alteredEIRFPLR'
        #chRefEIR.Minimum_Part_Load_Ratio = 0.20
        #chRefEIR.Maximum_Part_Load_Ratio = 1.03
        #chRefEIR.Optimum_Part_Load_Ratio = 1.0
        #chRefEIR.Minimum_Unloading_Ratio = 0.20
        #chRefEIR.Fraction_of_Compressor_Electric_Consumption_Rejected_by_Condenser = 1.0
        #chRefEIR.Leaving_Chilled_Water_Lower_Temperature_Limit = 2.0
        #chRefEIR.Chiller_Flow_Mode_Type = 'ConstantFlow'
        #chRefEIR.Design_Heat_Recovery_Water_Flow_Rate = 0.0
        addCurves = True
    if addCurves:
        capFT = theIdf.newidfobject('Curve:Biquadratic'.upper())
        capFT.Name = 'qqReform19XRCAPFT'
        capFT.Coefficient1_Constant = 7.863855E-01
        capFT.Coefficient2_x = 3.259744E-02
        capFT.Coefficient3_x2 = -1.927704E-03
        capFT.Coefficient4_y = 4.333411E-03
        capFT.Coefficient5_y2 = -6.022390E-04
        capFT.Coefficient6_xy = 1.809424E-03
        capFT.Minimum_Value_of_x = 7.22
        capFT.Maximum_Value_of_x = 12.78
        capFT.Minimum_Value_of_y = 19.02
        capFT.Maximum_Value_of_y = 33.61
        eirFT = theIdf.newidfobject('Curve:Biquadratic'.upper())
        eirFT.Name = 'qqReform19XREIRFT'
        eirFT.Coefficient1_Constant = 9.612126E-01
        eirFT.Coefficient2_x = -1.211702E-02
        eirFT.Coefficient3_x2 = 1.782802E-04
        eirFT.Coefficient4_y = -2.807827E-03
        eirFT.Coefficient5_y2 = 2.421828E-04
        eirFT.Coefficient6_xy = 1.165934E-05
        eirFT.Minimum_Value_of_x = 7.22
        eirFT.Maximum_Value_of_x = 12.78
        eirFT.Minimum_Value_of_y = 19.02
        eirFT.Maximum_Value_of_y = 33.61
        fPLR = theIdf.newidfobject('Curve:Bicubic'.upper())
        fPLR.Name = 'alteredEIRFPLR'
        fPLR.Coefficient1_Constant = -1.922490E-02
        fPLR.Coefficient2_x = 1.026695E-02
        fPLR.Coefficient3_x2 = -3.079249E-05
        fPLR.Coefficient4_y = 0.04326860
        fPLR.Coefficient5_y2 = 0.26946910
        fPLR.Coefficient6_xy = -8.952298E-03
        fPLR.Coefficient7_x3 = 0.000000E+00
        fPLR.Coefficient8_y3 = 0.69247960
        fPLR.Coefficient9_x2y = 0.000000E+00
        fPLR.Coefficient10_xy2 = 0.000000E+00
        fPLR.Minimum_Value_of_x = 13.95
        fPLR.Maximum_Value_of_x = 32.79
        fPLR.Minimum_Value_of_y = 0.20
        fPLR.Maximum_Value_of_y = 1.03
    theIdf.saveas(newFileName)

def measHS52_HtRecCh(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS52',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    bldgCodeSizeMult = {'Hospital':4.0,
         'HotelLarge':8.0,
         'OfficeLarge':1.0,
         'SchoolSecondary':0.1}
    mult = bldgCodeSizeMult[bldgCode]
    capW = float(optionCode) * 1000.0 * mult
    chEIRs = theIdf.idfobjects["Chiller:Electric:EIR".upper()]
    chRefEIRs = theIdf.idfobjects["Chiller:Electric:ReformulatedEIR".upper()]
    blrHtWtrs = theIdf.idfobjects["Boiler:HotWater".upper()] #done
    stPtSchds = theIdf.idfobjects["SetpointManager:Scheduled".upper()] #done
    stPtSchdStPtNdNames = [sps.Setpoint_Node_or_NodeList_Name.lower() for sps in stPtSchds]
    #print "Number of boilers: ", len(blrHtWtrs)
    wtrHtMixds = theIdf.idfobjects["WaterHeater:Mixed".upper()] #done
    if len(chEIRs) + len(chRefEIRs) > 0:
        #find the plantLoop object that references the chillers
        chEIRNames = [chlr.Name for chlr in chEIRs]
        chRefEIRNames = [chlr.Name for chlr in chRefEIRs]
        plantLoopWChlrs = findPlantLoopsUsingObjNames(theIdf,chEIRNames + chRefEIRNames)
        plantLoopWChlrObj = theIdf.getobject('PlantLoop'.upper(), plantLoopWChlrs[0])
        #change the chillers to 'notmodulated'
        for chEIR in chEIRs:
            chEIR.Chiller_Flow_Mode = 'NotModulated'
        for chRefEIR in chRefEIRs:
            chRefEIR.Chiller_Flow_Mode_Type = 'NotModulated'
        # branch (CoolSys1 Supply Inlet Branch)
        brchListCoolSupply = theIdf.getobject('BranchList'.upper(),plantLoopWChlrObj.Plant_Side_Branch_List_Name)
        brchCoolSupIn = theIdf.getobject('Branch'.upper(),brchListCoolSupply.Branch_1_Name)
        # add the chillers to the cool supply branch
        brchCoolSupIn.Component_2_Object_Type = 'Chiller:Electric:ReformulatedEIR'
        brchCoolSupIn.Component_2_Name = 'Chiller-HtRcvry-SWH' #was 1
        brchCoolSupIn.Component_2_Inlet_Node_Name = brchCoolSupIn.Component_1_Outlet_Node_Name
        brchCoolSupIn.Component_2_Outlet_Node_Name = 'Chiller-HtRcvry-SWH-water-outlet'
        brchCoolSupIn.Component_2_Branch_Control_Type = 'Passive'
        brchCoolSupIn.Component_3_Object_Type = 'Chiller:Electric:ReformulatedEIR'
        brchCoolSupIn.Component_3_Name = 'Chiller-HtRcvry-HtSys' #was 2
        brchCoolSupIn.Component_3_Inlet_Node_Name = 'Chiller-HtRcvry-SWH-water-outlet'
        brchCoolSupIn.Component_3_Outlet_Node_Name = 'Chiller-HtRcvry-HtSys-water-outlet'
        brchCoolSupIn.Component_3_Branch_Control_Type = 'Passive'
        # Chiller:Electric:ReformulatedEIRcreate the heat recovery chiller for SWH
        chHtRecSwh = theIdf.newidfobject('Chiller:Electric:ReformulatedEIR'.upper())
        chHtRecSwh.Name = 'Chiller-HtRcvry-SWH'
        chHtRecSwh.Reference_Capacity = capW / 2 #divided by two now because two chillers
        chHtRecSwh.Reference_COP = 6.79
        chHtRecSwh.Reference_Leaving_Chilled_Water_Temperature = 6.67
        chHtRecSwh.Reference_Leaving_Condenser_Water_Temperature = 35.0
        chHtRecSwh.Reference_Chilled_Water_Flow_Rate = 'autosize'
        chHtRecSwh.Reference_Condenser_Water_Flow_Rate = 'autosize'
        chHtRecSwh.Cooling_Capacity_Function_of_Temperature_Curve_Name = 'WC_CENT_2010_PB_CAPFT-HtRcvry'
        chHtRecSwh.Electric_Input_to_Cooling_Output_Ratio_Function_of_Temperature_Curve_Name = 'WC_CENT_2010_PB_EIRFT-HtRcvry'
        chHtRecSwh.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Type = 'LeavingCondenserWaterTemperature'
        chHtRecSwh.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Name = 'WC_CENT_300to600_2010_PB_EIRFPLR-HtRcvry'
        chHtRecSwh.Minimum_Part_Load_Ratio = 0.1
        chHtRecSwh.Maximum_Part_Load_Ratio = 1.0
        chHtRecSwh.Optimum_Part_Load_Ratio = 1.0
        chHtRecSwh.Minimum_Unloading_Ratio = 0.1
        chHtRecSwh.Chilled_Water_Inlet_Node_Name = brchCoolSupIn.Component_2_Inlet_Node_Name
        chHtRecSwh.Chilled_Water_Outlet_Node_Name = brchCoolSupIn.Component_2_Outlet_Node_Name
        chHtRecSwh.Condenser_Inlet_Node_Name = 'Chiller-HtRcvry-SWH Water Cond Inlet Node'
        chHtRecSwh.Condenser_Outlet_Node_Name = 'Chiller-HtRcvry-SWH Water Cond Outlet Node'
        chHtRecSwh.Fraction_of_Compressor_Electric_Consumption_Rejected_by_Condenser = ''
        chHtRecSwh.Leaving_Chilled_Water_Lower_Temperature_Limit = 2.0
        chHtRecSwh.Chiller_Flow_Mode_Type = 'NotModulated'
        chHtRecSwh.Design_Heat_Recovery_Water_Flow_Rate = 0.0
        chHtRecSwh.Heat_Recovery_Inlet_Node_Name = ''
        chHtRecSwh.Heat_Recovery_Outlet_Node_Name = ''
        chHtRecSwh.Sizing_Factor = 0.1
        # brach (SWHSys1 Supply Heat Recovery Equipment Branch)
        brchHtRecEqSWH = theIdf.newidfobject('Branch'.upper())
        brchHtRecEqSWH.Name = 'SWHSys1 Supply Heat Recovery Equipment Branch'
        brchHtRecEqSWH.Maximum_Flow_Rate = 0
        brchHtRecEqSWH.Pressure_Drop_Curve_Name = ''
        brchHtRecEqSWH.Component_1_Object_Type = 'Chiller:Electric:ReformulatedEIR'
        brchHtRecEqSWH.Component_1_Name = chHtRecSwh.Name
        brchHtRecEqSWH.Component_1_Inlet_Node_Name = chHtRecSwh.Condenser_Inlet_Node_Name
        brchHtRecEqSWH.Component_1_Outlet_Node_Name = chHtRecSwh.Condenser_Outlet_Node_Name
        brchHtRecEqSWH.Component_1_Branch_Control_Type = 'Active'
        # Chiller:Electric:ReformulatedEIR create the heat recovery chiller for HtSys
        chHtRecHtSys = theIdf.newidfobject('Chiller:Electric:ReformulatedEIR'.upper())
        chHtRecHtSys.Name = 'Chiller-HtRcvry-HtSys'
        chHtRecHtSys.Reference_Capacity = capW / 2 #divided by two now because two chillers
        chHtRecHtSys.Reference_COP = 6.79
        chHtRecHtSys.Reference_Leaving_Chilled_Water_Temperature = 6.67
        chHtRecHtSys.Reference_Leaving_Condenser_Water_Temperature = 35.0
        chHtRecHtSys.Reference_Chilled_Water_Flow_Rate = 'autosize'
        chHtRecHtSys.Reference_Condenser_Water_Flow_Rate = 'autosize'
        chHtRecHtSys.Cooling_Capacity_Function_of_Temperature_Curve_Name = 'WC_CENT_2010_PB_CAPFT-HtRcvry'
        chHtRecHtSys.Electric_Input_to_Cooling_Output_Ratio_Function_of_Temperature_Curve_Name = 'WC_CENT_2010_PB_EIRFT-HtRcvry'
        chHtRecHtSys.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Type = 'LeavingCondenserWaterTemperature'
        chHtRecHtSys.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Name = 'WC_CENT_300to600_2010_PB_EIRFPLR-HtRcvry'
        chHtRecHtSys.Minimum_Part_Load_Ratio = 0.1
        chHtRecHtSys.Maximum_Part_Load_Ratio = 1.0
        chHtRecHtSys.Optimum_Part_Load_Ratio = 1.0
        chHtRecHtSys.Minimum_Unloading_Ratio = 0.1
        chHtRecHtSys.Chilled_Water_Inlet_Node_Name = brchCoolSupIn.Component_3_Inlet_Node_Name
        chHtRecHtSys.Chilled_Water_Outlet_Node_Name = brchCoolSupIn.Component_3_Outlet_Node_Name
        chHtRecHtSys.Condenser_Inlet_Node_Name = 'Chiller-HtRcvry-HtSys Water Cond Inlet Node'
        chHtRecHtSys.Condenser_Outlet_Node_Name = 'Chiller-HtRcvry-HtSys Water Cond Outlet Node'
        chHtRecHtSys.Fraction_of_Compressor_Electric_Consumption_Rejected_by_Condenser = ''
        chHtRecHtSys.Leaving_Chilled_Water_Lower_Temperature_Limit = 2.0
        chHtRecHtSys.Chiller_Flow_Mode_Type = 'NotModulated'
        chHtRecHtSys.Design_Heat_Recovery_Water_Flow_Rate = 0.0
        chHtRecHtSys.Heat_Recovery_Inlet_Node_Name = ''
        chHtRecHtSys.Heat_Recovery_Outlet_Node_Name = ''
        chHtRecHtSys.Sizing_Factor = 0.1
        # brach (HeatSys1 Supply Heat Recovery Equipment Branch)
        brchHtRecEqHtSys = theIdf.newidfobject('Branch'.upper())
        brchHtRecEqHtSys.Name = 'HeatSys1 Supply Heat Recovery Equipment Branch'
        brchHtRecEqHtSys.Maximum_Flow_Rate = 0
        brchHtRecEqHtSys.Pressure_Drop_Curve_Name = ''
        brchHtRecEqHtSys.Component_1_Object_Type = 'Chiller:Electric:ReformulatedEIR'
        brchHtRecEqHtSys.Component_1_Name = chHtRecHtSys.Name
        brchHtRecEqHtSys.Component_1_Inlet_Node_Name = chHtRecHtSys.Condenser_Inlet_Node_Name
        brchHtRecEqHtSys.Component_1_Outlet_Node_Name = chHtRecHtSys.Condenser_Outlet_Node_Name
        brchHtRecEqHtSys.Component_1_Branch_Control_Type = 'Active'
        #create the performance curves for the chillers
        #  Curve:Biquadratic (WC_Cent_2010_PB_CAPFT-HtRcvry)
        chCapFt = theIdf.newidfobject("Curve:Biquadratic".upper(), 'WC_Cent_2010_PB_CAPFT-HtRcvry')
        chCapFt.Coefficient1_Constant = 0.536234
        chCapFt.Coefficient2_x = 0.005581
        chCapFt.Coefficient3_x2 = -0.0013654
        chCapFt.Coefficient4_y = 0.0488966
        chCapFt.Coefficient5_y2 = -0.0012018
        chCapFt.Coefficient6_xy = 0.0010523
        chCapFt.Minimum_Value_of_x = 2.0
        chCapFt.Maximum_Value_of_x = 15.0
        chCapFt.Minimum_Value_of_y = 17.78
        chCapFt.Maximum_Value_of_y = 100.0
        chCapFt.Minimum_Curve_Output = 0.0
        chCapFt.Maximum_Curve_Output = 5.0
        #  Curve:Biquadratic (WC_Cent_2010_PB_EIRFT-HtRcvry)
        chEirFt = theIdf.newidfobject("Curve:Biquadratic".upper(), 'WC_Cent_2010_PB_EIRFT-HtRcvry')
        chEirFt.Coefficient1_Constant = 1.0821822
        chEirFt.Coefficient2_x = 0.0042977
        chEirFt.Coefficient3_x2 = -0.0013182
        chEirFt.Coefficient4_y = -0.0260781
        chEirFt.Coefficient5_y2 = 0.0008256
        chEirFt.Coefficient6_xy = -0.0006013
        chEirFt.Minimum_Value_of_x = 2.0
        chEirFt.Maximum_Value_of_x = 15.0
        chEirFt.Minimum_Value_of_y = 17.78
        chEirFt.Maximum_Value_of_y = 100.0
        chEirFt.Minimum_Curve_Output = 0.0
        chEirFt.Maximum_Curve_Output = 5.0
        #  Curve:Bicubic (WC_Cent_300TO600_2010_PB_EIRFPLR-HtRcvry)
        chEirPlr = theIdf.newidfobject("Curve:Bicubic".upper(), 'WC_Cent_300TO600_2010_PB_EIRFPLR-HtRcvry')
        chEirPlr.Coefficient1_Constant = -0.1360532
        chEirPlr.Coefficient2_x = 0.008642703
        chEirPlr.Coefficient3_x2 = 3.855583e-06
        chEirPlr.Coefficient4_y = 1.024034
        chEirPlr.Coefficient5_y2 = 0.06047444
        chEirPlr.Coefficient6_xy = -0.00894786
        chEirPlr.Coefficient7_x3 = 0.0
        chEirPlr.Coefficient8_y3 = 0.05706602
        chEirPlr.Coefficient9_x2y = 0.0
        chEirPlr.Coefficient10_xy2 = 0.0
        chEirPlr.Minimum_Value_of_x = 17.78
        chEirPlr.Maximum_Value_of_x = 100
        chEirPlr.Minimum_Value_of_y = 0.19
        chEirPlr.Maximum_Value_of_y = 1.03
        chEirPlr.Minimum_Curve_Output = 0.0
        chEirPlr.Maximum_Curve_Output = 5.0
        # find the Plant Loop objects for the SWH and Heating System
        blrNames = [blr.Name for blr in blrHtWtrs]
        plantLoopWBlrs = findPlantLoopsUsingObjNames(theIdf,blrNames)
        plantLoopWBlrObj = theIdf.getobject('PlantLoop'.upper(), plantLoopWBlrs[0]) #this seems to work in for OfficeLarge with boilers on two different loops
        swhNames = [swhs.Name for swhs in wtrHtMixds]
        plantLoopWswhs = findPlantLoopsUsingObjNames(theIdf,swhNames)
        plantLoopWswhsObj = theIdf.getobject('PlantLoop'.upper(), plantLoopWswhs[0])
        if any(nm in plantLoopWBlrs for nm in plantLoopWswhs):
            print "A PlantLoop contains both a boiler a water heater"
        swhSupplyBranchList = theIdf.getobject('BranchList'.upper(), plantLoopWswhsObj.Plant_Side_Branch_List_Name)
        # move the supply equipment branch to be outlet branch
        brnchNameSWHsupplyWithEq = ''
        revisedListBranchs = []
        for fld in swhSupplyBranchList.fieldnames:
            if 'Branch' in fld:
                branchName = swhSupplyBranchList[fld]
                curBranch = theIdf.getobject('Branch'.upper(), branchName)
                if curBranch:
                    if 'waterheater' in curBranch.Component_1_Object_Type.lower():
                        brnchNameSWHsupplyWithEq = branchName
                        revisedListBranchs.append(brchHtRecEqSWH.Name) # put the heat recovery branch first
                        revisedListBranchs.append(curBranch.Name)
                    elif 'Bypass' in swhSupplyBranchList[fld]:
                        delObject(theIdf,curBranch.Component_1_Object_Type, curBranch.Component_1_Name)
                        delObject(theIdf,'Branch',swhSupplyBranchList[fld])
                    elif 'Outlet' in swhSupplyBranchList[fld]:
                        delObject(theIdf,curBranch.Component_1_Object_Type, curBranch.Component_1_Name)
                        delObject(theIdf,'Branch',swhSupplyBranchList[fld])
                    else:
                        revisedListBranchs.append(branchName)
        if brnchNameSWHsupplyWithEq:
            branchSwhEq = theIdf.getobject('Branch'.upper(), brnchNameSWHsupplyWithEq)
            swhObj = theIdf.getobject(branchSwhEq.Component_1_Object_Type.upper(),branchSwhEq.Component_1_Name)
            swhObj.Use_Side_Outlet_Node_Name = plantLoopWswhsObj.Plant_Side_Outlet_Node_Name
            branchSwhEq.Component_1_Outlet_Node_Name = plantLoopWswhsObj.Plant_Side_Outlet_Node_Name
        revisedBranchListSWH = theIdf.newidfobject('BranchList'.upper())
        revisedBranchListSWH.Name = swhSupplyBranchList.Name
        for br in revisedListBranchs:
            appendFieldValue(revisedBranchListSWH,br)
        theIdf.removeidfobject(swhSupplyBranchList)
        # update connector objects
        swhSupplyCnctLst = theIdf.getobject('ConnectorList'.upper(), plantLoopWswhsObj.Plant_Side_Connector_List_Name)
        if swhSupplyCnctLst.Connector_1_Object_Type == 'Connector:Splitter':
            swhSupplySpltrName = swhSupplyCnctLst.Connector_1_Name
        elif swhSupplyCnctLst.Connector_2_Object_Type == 'Connector:Splitter':
            swhSupplySpltrName = swhSupplyCnctLst.Connector_2_Name
        if swhSupplyCnctLst.Connector_1_Object_Type == 'Connector:Mixer':
            swhSupplyMxrName = swhSupplyCnctLst.Connector_1_Name
        elif swhSupplyCnctLst.Connector_2_Object_Type == 'Connector:Mixer':
            swhSupplyMxrName = swhSupplyCnctLst.Connector_2_Name
        swhSupplySpltr = theIdf.getobject('Connector:Splitter'.upper(), swhSupplySpltrName)
        #Philip suggested this undocumented way of using the .obj
        swhSupplySpltrFldLst = swhSupplySpltr.obj
        swhSupplySpltrFldLst.pop(-1)
        swhSupplySpltrFldLst.pop(2)
        swhSupplySpltrFldLst.append(brchHtRecEqSWH.Name)
        swhSupplyMxr = theIdf.getobject('Connector:Mixer'.upper(), swhSupplyMxrName)
        swhSupplyMxrFldLst = swhSupplyMxr.obj
        swhSupplyMxrFldLst.pop(-1)
        swhSupplyMxrFldLst.pop(2)
        swhSupplyMxrFldLst.append(brchHtRecEqSWH.Name)
        # reconfigure heating system branches
        htsysSupplyBranchList = theIdf.getobject('BranchList'.upper(), plantLoopWBlrObj.Plant_Side_Branch_List_Name)
        brnchNameHtSysSupplyWithEq =''
        curBlrName = ''
        for fld in htsysSupplyBranchList.fieldnames:
            if 'Branch' in fld:
                branchName = htsysSupplyBranchList[fld]
                curBranch = theIdf.getobject('Branch'.upper(), branchName)
                if curBranch:
                    if 'boiler' in curBranch.Component_1_Object_Type.lower():
                        brnchNameHtSysSupplyWithEq = branchName
                        htsysSupplyBranchList[fld] = brchHtRecEqHtSys.Name
                        curBlrName = curBranch.Component_1_Name #saved for the outlet branch
                        theIdf.removeidfobject(curBranch)
                    elif 'Outlet' in htsysSupplyBranchList[fld]:
                        brnchNameHtSysOutlet = branchName
                        if 'pipe' in curBranch.Component_1_Object_Type.lower():
                            oldPipe = theIdf.getobject(curBranch.Component_1_Object_Type.upper(), curBranch.Component_1_Name)
                            theIdf.removeidfobject(oldPipe)
                        curBranch.Component_1_Object_Type = 'Boiler:HotWater'
                        curBranch.Component_1_Name = curBlrName
                        curBlr = theIdf.getobject('Boiler:HotWater'.upper(), curBlrName)
                        curBranch.Component_1_Inlet_Node_Name = curBlr.Boiler_Water_Inlet_Node_Name
                        curBranch.Component_1_Branch_Control_Type = 'Active'
                        for stPtSchd in stPtSchds:
                            if stPtSchd.Setpoint_Node_or_NodeList_Name == curBlr.Boiler_Water_Outlet_Node_Name:
                                theIdf.removeidfobject(stPtSchd)
                                break
                        curBlr.Boiler_Water_Outlet_Node_Name = plantLoopWBlrObj.Plant_Side_Outlet_Node_Name
                        curBlr.Boiler_Flow_Mode = 'NotModulated'
                        # add PlantEquipmentOperation:ComponentSetpoint
                        htsysPltEqOpStPt = theIdf.newidfobject("PlantEquipmentOperation:ComponentSetpoint".upper(), 'qqHtSysOperationSetpoint')
                        htsysPltEqOpStPt.Equipment_1_Object_Type = 'Boiler:HotWater'
                        htsysPltEqOpStPt.Equipment_1_Name = curBlr.Name
                        htsysPltEqOpStPt.Demand_Calculation_1_Node_Name = curBlr.Boiler_Water_Inlet_Node_Name
                        htsysPltEqOpStPt.Setpoint_1_Node_Name = curBlr.Boiler_Water_Outlet_Node_Name
                        htsysPltEqOpStPt.Component_1_Flow_Rate = 'autosize'
                        htsysPltEqOpStPt.Operation_1_Type = 'heating'
        # update connector objects
        htwtrSupplyCnctLst = theIdf.getobject('ConnectorList'.upper(), plantLoopWBlrObj.Plant_Side_Connector_List_Name)
        if htwtrSupplyCnctLst.Connector_1_Object_Type == 'Connector:Splitter':
            htwtrSupplySpltrName = htwtrSupplyCnctLst.Connector_1_Name
        elif htwtrSupplyCnctLst.Connector_2_Object_Type == 'Connector:Splitter':
            htwtrSupplySpltrName = htwtrSupplyCnctLst.Connector_2_Name
        if htwtrSupplyCnctLst.Connector_1_Object_Type == 'Connector:Mixer':
            htwtrSupplyMxrName = htwtrSupplyCnctLst.Connector_1_Name
        elif htwtrSupplyCnctLst.Connector_2_Object_Type == 'Connector:Mixer':
            htwtrSupplyMxrName = htwtrSupplyCnctLst.Connector_2_Name
        htwtrSupplySpltr = theIdf.getobject('Connector:Splitter'.upper(), htwtrSupplySpltrName)
        for fld in htwtrSupplySpltr.fieldnames:
            if htwtrSupplySpltr[fld] == brnchNameHtSysSupplyWithEq:
                htwtrSupplySpltr[fld] = brchHtRecEqHtSys.Name
        htwtrSupplyMxr = theIdf.getobject('Connector:Mixer'.upper(), htwtrSupplyMxrName)
        for fld in htwtrSupplyMxr.fieldnames:
            if htwtrSupplyMxr[fld] == brnchNameHtSysSupplyWithEq:
                htwtrSupplyMxr[fld] = brchHtRecEqHtSys.Name
        # work on htsys control changes
        htsysPltEqOpSchms = theIdf.getobject('PlantEquipmentOperationSchemes'.upper(), plantLoopWBlrObj.Plant_Equipment_Operation_Scheme_Name)
        htSysOpSchm = theIdf.getobject(htsysPltEqOpSchms.Control_Scheme_1_Object_Type.upper(), htsysPltEqOpSchms.Control_Scheme_1_Name)
        hrSysEqLst = theIdf.getobject('PlantEquipmentList'.upper(),htSysOpSchm.Range_1_Equipment_List_Name)
        theIdf.removeidfobject(hrSysEqLst)
        theIdf.removeidfobject(htSysOpSchm)
        htsysPltEqOpSchms.Control_Scheme_1_Object_Type = 'PlantEquipmentOperation:ComponentSetpoint'
        htsysPltEqOpSchms.Control_Scheme_1_Name = htsysPltEqOpStPt.Name
        # work on existing chiller control changes
        chPltEqOpSchms = theIdf.getobject('PlantEquipmentOperationSchemes'.upper(), plantLoopWChlrObj.Plant_Equipment_Operation_Scheme_Name)
        chOpSchm = theIdf.getobject(chPltEqOpSchms.Control_Scheme_1_Object_Type.upper(), chPltEqOpSchms.Control_Scheme_1_Name)
        chEqLst1 = theIdf.getobject('PlantEquipmentList'.upper(),chOpSchm.Range_1_Equipment_List_Name)
        theIdf.removeidfobject(chEqLst1)
        if chOpSchm.Range_2_Equipment_List_Name:
            chEqLst2 = theIdf.getobject('PlantEquipmentList'.upper(),chOpSchm.Range_2_Equipment_List_Name)
            theIdf.removeidfobject(chEqLst2)
        theIdf.removeidfobject(chOpSchm)
        # SetpointManager:Scheduled for added chillers
        schNameForStPtMan = ''
        for stPtSchd in stPtSchds:
            if stPtSchd.Setpoint_Node_or_NodeList_Name.lower() == plantLoopWChlrObj.Plant_Side_Outlet_Node_Name.lower():
                schNameForStPtMan = stPtSchd.Schedule_Name
        # add PlantEquipmentOperation:ComponentSetpoint
        chPltEqOpStPt = theIdf.newidfobject("PlantEquipmentOperation:ComponentSetpoint".upper(), 'qqChOperationSetpoint')
        chEIRNamesInCntrlOrder = [chHtRecSwh.Name,chHtRecHtSys.Name]
        chEIRNamesInCntrlOrder.extend(chRefEIRNames)
        for chName in chEIRNamesInCntrlOrder:
            ch = theIdf.getobject('Chiller:Electric:ReformulatedEIR'.upper(),chName)
            appendFieldValue(chPltEqOpStPt,'Chiller:Electric:ReformulatedEIR') # Equipment_1_Object_Type
            appendFieldValue(chPltEqOpStPt,ch.Name) # Equipment_1_Name
            appendFieldValue(chPltEqOpStPt,ch.Chilled_Water_Inlet_Node_Name) # Demand_Calculation_1_Node_Name
            appendFieldValue(chPltEqOpStPt,ch.Chilled_Water_Outlet_Node_Name) # Setpoint_1_Node_Name
            appendFieldValue(chPltEqOpStPt,'autosize') # Component_1_Flow_Rate
            appendFieldValue(chPltEqOpStPt,'cooling') # Operation_1_Type
            if ch.Chilled_Water_Outlet_Node_Name.lower() not in stPtSchdStPtNdNames:
                curStPtMgrSch = theIdf.newidfobject("SetpointManager:Scheduled".upper(), 'qqSetPtMan-' + ch.Chilled_Water_Outlet_Node_Name)
                curStPtMgrSch.Control_Variable = 'Temperature'
                curStPtMgrSch.Schedule_Name = schNameForStPtMan
                curStPtMgrSch.Setpoint_Node_or_NodeList_Name = ch.Chilled_Water_Outlet_Node_Name
        for chEIR in chEIRs:
            appendFieldValue(chPltEqOpStPt,'Chiller:Electric:EIR') # Equipment_1_Object_Type
            appendFieldValue(chPltEqOpStPt,chEIR.Name) # Equipment_1_Name
            appendFieldValue(chPltEqOpStPt,chEIR.Chilled_Water_Inlet_Node_Name) # Demand_Calculation_1_Node_Name
            appendFieldValue(chPltEqOpStPt,chEIR.Chilled_Water_Outlet_Node_Name) # Setpoint_1_Node_Name
            appendFieldValue(chPltEqOpStPt,'autosize') # Component_1_Flow_Rate
            appendFieldValue(chPltEqOpStPt,'cooling') # Operation_1_Type
            if chEIR.Chilled_Water_Outlet_Node_Name.lower() not in stPtSchdStPtNdNames:
                curStPtMgrSch = theIdf.newidfobject("SetpointManager:Scheduled".upper(), 'qqSetPtMan-' + chEIR.Chilled_Water_Outlet_Node_Name)
                curStPtMgrSch.Control_Variable = 'Temperature'
                curStPtMgrSch.Schedule_Name = schNameForStPtMan
                curStPtMgrSch.Setpoint_Node_or_NodeList_Name = chEIR.Chilled_Water_Outlet_Node_Name
        chPltEqOpSchms.Control_Scheme_1_Object_Type = 'PlantEquipmentOperation:ComponentSetpoint'
        chPltEqOpSchms.Control_Scheme_1_Name = chPltEqOpStPt.Name
##        stPtMgrSchChSWH = theIdf.newidfobject("SetpointManager:Scheduled".upper(), 'qqSetPtMan-' + chHtRecSwh.Name)
##        stPtMgrSchChSWH.Control_Variable = 'Temperature'
##        stPtMgrSchChSWH.Schedule_Name = schNameForStPtMan
##        stPtMgrSchChSWH.Setpoint_Node_or_NodeList_Name = chHtRecSwh.Chilled_Water_Outlet_Node_Name
##        stPtMgrSchChHtSys = theIdf.newidfobject("SetpointManager:Scheduled".upper(), 'qqSetPtMan-' + chHtRecHtSys.Name)
##        stPtMgrSchChHtSys.Control_Variable = 'Temperature'
##        stPtMgrSchChHtSys.Schedule_Name = schNameForStPtMan
##        stPtMgrSchChHtSys.Setpoint_Node_or_NodeList_Name = chHtRecHtSys.Chilled_Water_Outlet_Node_Name
    theIdf.saveas(newFileName)

def measHHE05_Boiler(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HHE05',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    adjBoilerEffCurv(theIdf)
    removeBoilerEMS(theIdf)
    theIdf.saveas(newFileName)

def adjBoilerEffCurv(idfVar):
    boilHWs = idfVar.idfobjects['Boiler:HotWater'.upper()]
    for boilHW in boilHWs:
        boilHW.Nominal_Thermal_Efficiency = 0.876
        boilHW.Normalized_Boiler_Efficiency_Curve_Name = 'qqMeasureBoilerCurveA'
    blrCrv = idfVar.newidfobject('Curve:Cubic'.upper())
    blrCrv.Name = 'qqMeasureBoilerCurveA'
    blrCrv.Coefficient1_Constant = 1.158186562
    blrCrv.Coefficient2_x =  -0.158186562
    blrCrv.Coefficient3_x2 = 0.0
    blrCrv.Coefficient4_x3 = 0.0
    blrCrv.Minimum_Value_of_x = 0.1
    blrCrv.Maximum_Value_of_x = 1.0
    blrCrv.Minimum_Curve_Output = 0.0
    blrCrv.Maximum_Curve_Output = 1.0

def removeBoilerEMS(idfVar):
    boilHWs = idfVar.idfobjects['Boiler:HotWater'.upper()]
    blrNms = [b.Name.lower() for b in boilHWs]
    emsSensors = idfVar.idfobjects['EnergyManagementSystem:Sensor'.upper()]
    for emsSensor in emsSensors:
        if emsSensor.OutputVariable_or_OutputMeter_Index_Key_Name.lower() in blrNms:
            delObject(idfVar,'EnergyManagementSystem:Sensor',emsSensor.Name)
    emsActs = idfVar.idfobjects['EnergyManagementSystem:Actuator'.upper()]
    actsToDelete = []
    for emsAct in emsActs:
        if 'boiler' in emsAct.Name.lower():
            actsToDelete.append(emsAct.Name)
    for emsAct in actsToDelete:
        delObject(idfVar,'EnergyManagementSystem:Actuator',emsAct)
    emsCallMans = idfVar.idfobjects['EnergyManagementSystem:ProgramCallingManager'.upper()]
    callManToDelete = []
    for emsCallMan in emsCallMans:
        if 'boiler' in emsCallMan.Name.lower():
            callManToDelete.append(emsCallMan.Name)
    for emsCallMan in callManToDelete:
        delObject(idfVar,'EnergyManagementSystem:ProgramCallingManager',emsCallMan)
    emsProgs = idfVar.idfobjects['EnergyManagementSystem:Program'.upper()]
    progToDelete = []
    for emsProg in emsProgs:
        if 'boiler' in emsProg.Name.lower():
            progToDelete.append(emsProg.Name)
    for emsProg in progToDelete:
        delObject(idfVar,'EnergyManagementSystem:Program',emsProg)

def measIE01_Trnsfrm(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'IE01',optionCode)
    adjustTransformerCapacity(theIdf,oldFileName)
    transformers = theIdf.idfobjects["ElectricLoadCenter:Transformer".upper()]
    for transformer in transformers:
        ratedkVA = transformer.Rated_Capacity / 1000.0  # convert kVA to VA (assuming 1 kVA = 1kW, no reactive component)
        # use values from IE-01-Transformers-Details.xlsx spreadsheet
        # based on Transformer rulemaking from April 2013 using the highest
        # efficiency level considered.
        if ratedkVA <= 15:
            transformer.Nameplate_Efficiency = 0.9916
        elif ratedkVA <= 30:
            transformer.Nameplate_Efficiency = 0.9930
        elif ratedkVA <= 45:
            transformer.Nameplate_Efficiency = 0.9936
        elif ratedkVA <= 75:
            transformer.Nameplate_Efficiency = 0.9944
        elif ratedkVA <= 112.5:
            transformer.Nameplate_Efficiency = 0.9948
        elif ratedkVA <= 150:
            transformer.Nameplate_Efficiency = 0.9951
        elif ratedkVA <= 225:
            transformer.Nameplate_Efficiency = 0.9956
        elif ratedkVA <= 300:
            transformer.Nameplate_Efficiency = 0.9958
        elif ratedkVA <= 500:
            transformer.Nameplate_Efficiency = 0.9963
        elif ratedkVA <= 750:
            transformer.Nameplate_Efficiency = 0.9967
        elif ratedkVA <= 1000:
            transformer.Nameplate_Efficiency = 0.9969
        else:
            transformer.Nameplate_Efficiency = 0.9969
    theIdf.saveas(newFileName)

def measHS59_ChlBeam(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS59','')
    adjustTransformerCapacity(theIdf,oldFileName)
    convertToSimpleWaterHeaters(theIdf)
    nameOfSchedule = retainOperatingScheduleNames(theIdf)
    deleteEMSforHVAC(theIdf)
    deleteHVAC(theIdf, 'HS59_ChlBeam')
    addDOAS(theIdf,nameOfSchedule,'HS59_ChlBeam')
    addChillBeamAndBaseboard(theIdf)
    fixZoneSplitter(theIdf)
    addHotWaterLoop(theIdf,'HS59_ChlBeam')
    addChilledWaterLoop(theIdf,"HS59_ChlBeam")
    fixZeroBranches(theIdf)
    fixRefrigRackAirInletNode(theIdf)
    #addExtraDiag(theIdf)
    theIdf.saveas(newFileName)

def convertToSimpleWaterHeaters(idfVar):
    waterHeatMixes = idfVar.idfobjects['WaterHeater:Mixed'.upper()]
    waterUseEqps = idfVar.idfobjects['WaterUse:Equipment'.upper()]
    # get the dictionary of which water heater goes with each water use equipment
    swhUseEqToWtrHtMx = createSwhUseEqToWtrHtMx(idfVar)
    cntr = 0
    for waterUseEqp in waterUseEqps:
        #print 'waterUseEqp: ', waterUseEqp.Name
        curSwh = swhUseEqToWtrHtMx[waterUseEqp.Name]
        #print 'curSwh: ', curSwh
        curSchNm = waterUseEqp.Flow_Rate_Fraction_Schedule_Name
        # get the multiplier for the zone associated with each water use equipment
        curMult = getMultBySWHuse(idfVar,waterUseEqp.Name)
        # search for one that matches that name and schedule name
        found = False
        for waterHeatMix in waterHeatMixes:
            if curSwh in waterHeatMix.Name and curSchNm == waterHeatMix.Use_Flow_Rate_Fraction_Schedule_Name:
                if is_number(waterHeatMix.Peak_Use_Flow_Rate):
                    waterHeatMix.Peak_Use_Flow_Rate = float(waterHeatMix.Peak_Use_Flow_Rate) + float(waterUseEqp.Peak_Flow_Rate) * curMult
                else:
                    waterHeatMix.Peak_Use_Flow_Rate = float(waterUseEqp.Peak_Flow_Rate) * curMult
                waterHeatMix.Use_Side_Inlet_Node_Name = ''
                waterHeatMix.Use_Side_Outlet_Node_Name = ''
                waterHeatMix.Use_Side_Effectiveness = ''
                waterHeatMix.Use_Side_Design_Flow_Rate = ''
                found = True
                break
        if not found:
            curSwhObj = idfVar.getobject('WaterHeater:Mixed'.upper(),curSwh)
            if not curSwhObj.Use_Flow_Rate_Fraction_Schedule_Name: # if blank
                curSwhObj.Use_Flow_Rate_Fraction_Schedule_Name = curSchNm
                curSwhObj.Peak_Use_Flow_Rate = float(waterUseEqp.Peak_Flow_Rate) * curMult
                curSwhObj.Use_Side_Inlet_Node_Name = ''
                curSwhObj.Use_Side_Outlet_Node_Name = ''
                curSwhObj.Use_Side_Effectiveness = ''
                curSwhObj.Use_Side_Design_Flow_Rate = ''
            else: #since it is already blank but was not found previously make a copy
                newSwhObj = returnCopyOfObj(idfVar,curSwhObj)
                newSwhObj.Name = curSwhObj.Name + ' ' + waterUseEqp.Name
                newSwhObj.Use_Flow_Rate_Fraction_Schedule_Name = curSchNm
                newSwhObj.Peak_Use_Flow_Rate = float(waterUseEqp.Peak_Flow_Rate) * curMult
                newSwhObj.Use_Side_Inlet_Node_Name = ''
                newSwhObj.Use_Side_Outlet_Node_Name = ''
                newSwhObj.Use_Side_Effectiveness = ''
                newSwhObj.Use_Side_Design_Flow_Rate = ''
    # now that equivalent water heaters have been created get rid of the WaterUse:Equipment and WaterUse:Connections objects
    waterUseEqps[:] =[]
    waterUseCnncts = idfVar.idfobjects['WaterUse:Connections'.upper()]
    waterUseCnncts[:] =[]

def createSwhUseEqToWtrHtMx(idfVar):
    waterHeatMixes = idfVar.idfobjects['WaterHeater:Mixed'.upper()]
    waterUseEqps = idfVar.idfobjects['WaterUse:Equipment'.upper()]
    waterUseCnncts = idfVar.idfobjects['WaterUse:Connections'.upper()]
    brnchs = idfVar.idfobjects['Branch'.upper()]
    brnchLsts = idfVar.idfobjects['BranchList'.upper()]
    plntLps = idfVar.idfobjects['PlantLoop'.upper()]
    useNameToCnnctName = {wuc.Water_Use_Equipment_1_Name:wuc.Name for wuc in waterUseCnncts}
    comp1NameToBrnchName = {b.Component_1_Name:b.Name for b in brnchs}
    brnchLstNameToPlntLpName = {pl.Demand_Side_Branch_List_Name:pl.Name for pl in plntLps}
    # Create dictionary to associate WaterUse:Equipment to WaterHeater:Mixed
    swhUseEqToWtrHtMx = {}
    # first assocate plant loops with water heaters
    pltLpToSwh = {}
    swhNames = [swhs.Name for swhs in waterHeatMixes]
    for swhName in swhNames:
        tempList = [swhName,]
        plantLoopWswhs = findPlantLoopsUsingObjNames(idfVar,tempList)
        if plantLoopWswhs:
            plantLoopWswhsObj = idfVar.getobject('PlantLoop'.upper(), plantLoopWswhs[0])
            pltLpToSwh[plantLoopWswhsObj.Name] = swhName
    # associate Branch names with each WaterUse:Equipment
    curBranchName = ''
    curCnnctName = ''
    curPlntLp = ''
    curWtrHtMxNm = ''
    for waterUseEqp in waterUseEqps:
        if waterUseEqp.Name in useNameToCnnctName:
            curCnnctName = useNameToCnnctName[waterUseEqp.Name]
            if curCnnctName in comp1NameToBrnchName:
                curBranchName = comp1NameToBrnchName[curCnnctName]
                for brnchLst in brnchLsts:
                    brnchLstFlds = brnchLst.obj
                    if curBranchName in brnchLstFlds:
                        curPlntLp = brnchLstNameToPlntLpName[brnchLst.Name]
                        break
        if curPlntLp in pltLpToSwh:
            curWtrHtMxNm =  pltLpToSwh[curPlntLp]
        swhUseEqToWtrHtMx[waterUseEqp.Name] = curWtrHtMxNm
    return swhUseEqToWtrHtMx

def getMultBySWHuse(idfVar,waterUseNm):
    zones = idfVar.idfobjects['Zone'.upper()]
    zoneNms = [z.Name.lower() for z in zones]
    curUseEq = idfVar.getobject('WaterUse:Equipment'.upper(),waterUseNm)
    curMult = 1.0
    if curUseEq.Zone_Name.lower() in zoneNms:
        curZone = idfVar.getobject('Zone'.upper(),curUseEq.Zone_Name)
        if curZone:
            curMult = float(curZone.Multiplier)
    return curMult

def retainOperatingScheduleNames(idfVar):
    setOfSchedules = set()
    fanCVs = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    for fanCV in fanCVs:
#        print fanCV.Name, fanCV.Availability_Schedule_Name
        setOfSchedules.add(fanCV.Availability_Schedule_Name)
    fanVVs = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    for fanVV in fanVVs:
#        print fanVV.Name, fanVV.Availability_Schedule_Name
        setOfSchedules.add(fanVV.Availability_Schedule_Name)
    fanOns = idfVar.idfobjects['Fan:OnOff'.upper()]
    for fanOn in fanOns:
#        print fanOn.Name, fanOn.Availability_Schedule_Name
        setOfSchedules.add(fanOn.Availability_Schedule_Name)
    schds = idfVar.idfobjects['Schedule:Compact'.upper()]
#    for schd in schds:
#        if schd.Name in setOfSchedules:
#            print schd
    if len(setOfSchedules) == 1:
        nameToUse = setOfSchedules.pop()
    else:
        bldgs =  idfVar.idfobjects['Building'.upper()]
        if "Strip" in bldgs[0].Name:
            nameToUse =  "Type1_FAN_SCH"
        elif "Retail" in bldgs[0].Name:
            nameToUse = "HVACOperationSchd"
        else:
            nameToUse = setOfSchedules.pop()
    #print nameToUse
    return nameToUse

def deleteHVAC(idfVar, calledFrom):
    hvacObjectsToDelete = [
         'AirLoopHVAC',
         'AirLoopHVAC:ControllerList',
         'AirLoopHVAC:OutdoorAirSystem',
         'AirLoopHVAC:OutdoorAirSystem:EquipmentList',
         'AirLoopHVAC:ReturnPath',
         'AirLoopHVAC:ReturnPlenum',
         'AirLoopHVAC:SupplyPath',
         'AirLoopHVAC:Unitary:Furnace:HeatCool',
         'AirLoopHVAC:UnitaryHeatCool',
         'AirLoopHVAC:UnitaryHeatPump:AirToAir',
         'AirLoopHVAC:UnitaryHeatPump:WaterToAir',
         'AirLoopHVAC:ZoneMixer',
         'AirLoopHVAC:ZoneSplitter',
         'AirTerminal:SingleDuct:Uncontrolled',
         'AirTerminal:SingleDuct:VAV:Reheat',
         'AvailabilityManager:NightCycle',
         'AvailabilityManager:Scheduled',
         'AvailabilityManagerAssignmentList',
         'Boiler:HotWater',
         'Branch',
         'BranchList',
         'Chiller:Electric:EIR',
         'Chiller:Electric:ReformulatedEIR',
         'Coil:Cooling:DX:SingleSpeed',
         'Coil:Cooling:DX:TwoSpeed',
         'Coil:Cooling:Water',
         'Coil:Cooling:WaterToAirHeatPump:EquationFit',
         'Coil:Heating:DX:SingleSpeed',
         'Coil:Heating:Electric',
         'Coil:Heating:Gas',
         'Coil:Heating:Water',
         'Coil:Heating:WaterToAirHeatPump:EquationFit',
         'CoilSystem:Cooling:DX',
         'CondenserEquipmentList',
         'CondenserEquipmentOperationSchemes',
         'CondenserLoop',
         'Connector:Mixer',
         'Connector:Splitter',
         'ConnectorList',
         'Controller:OutdoorAir',
         'Controller:MechanicalVentilation',
         'Controller:WaterCoil',
         'CoolingTower:TwoSpeed',
         'DesignSpecification:ZoneAirDistribution',
         'EvaporativeFluidCooler:SingleSpeed',
         'Fan:ConstantVolume',
         'Fan:OnOff',
         'Fan:VariableVolume',
         'Fan:ZoneExhaust',
         'HeatExchanger:AirToAir:SensibleAndLatent',
         'Humidifier:Steam:Electric',
         'NodeList',
         'OutdoorAir:Mixer',
         'OutdoorAir:Node',
         'OutdoorAir:NodeList',
         'Output:PreprocessorMessage',
         'Pipe:Adiabatic',
         'PlantEquipmentList',
         'PlantEquipmentOperation:ComponentSetpoint',
         'PlantEquipmentOperation:CoolingLoad',
         'PlantEquipmentOperation:HeatingLoad',
         'PlantEquipmentOperationSchemes',
         'PlantLoop',
         'Pump:ConstantSpeed',
         'Pump:VariableSpeed',
         'HeaderedPumps:VariableSpeed',
         'SetpointManager:MixedAir',
         'SetpointManager:OutdoorAirPretreat',
         'SetpointManager:OutdoorAirReset',
         'SetpointManager:Scheduled',
         'SetpointManager:Scheduled:DualSetpoint',
         'SetpointManager:SingleZone:Reheat',
         'SetpointManager:SingleZone:Heating',
         'SetpointManager:SingleZone:Cooling',
         'SetpointManager:WarmestTemperatureFlow',
         'SetpointManager:SingleZone:Humidity:Maximum',
         'SetpointManager:SingleZone:Humidity:Minimum',
         'SetpointManager:MultiZone:Humidity:Minimum',
         'SetpointManager:MultiZone:Humidity:Maximum',
         'SETPOINTMANAGER:FOLLOWGROUNDTEMPERATURE',
         'Sizing:System',
         'Sizing:Plant',
         # 'WaterHeater:Mixed', removed
         'WaterHeater:Sizing',
         'WaterUse:Connections',
         'ZoneHVAC:AirDistributionUnit',
         'ZoneHVAC:EquipmentConnections',
         'ZoneHVAC:EquipmentList',
         'ZoneHVAC:FourPipeFanCoil',
         'ZoneHVAC:PackagedTerminalAirConditioner',
         'ZoneHVAC:HighTemperatureRadiant',
         'ZoneHVAC:UnitHeater',
         ]
    if calledFrom == 'HS57_VRF':
        hvacObjectsToDelete.extend([
         'DesignSpecification:OutdoorAir',
         'Sizing:Zone',
         'ThermostatSetpoint:SingleHeating',
         'ThermostatSetpoint:DualSetpoint',
         'ZoneControl:Thermostat',
                          ])
    for objName in hvacObjectsToDelete:
        epObjs = idfVar.idfobjects[objName.upper()]
        epObjs[:] = []

def addDOAS(idfVar,fanScheduleName,calledFrom):
    #calledFrom can either be 'HS18_RadDOAS'or 'HS59_ChlBeam'
    sizSys = idfVar.idfobjects['Sizing:System'.upper()]
    idfVar.newidfobject('Sizing:System'.upper())
    sizSys[-1].AirLoop_Name = 'DOAS'
    sizSys[-1].Type_of_Load_to_Size_On = 'VentilationRequirement' #was 'Sensible'
    sizSys[-1].Design_Outdoor_Air_Flow_Rate = 'autosize'
    sizSys[-1].Central_Heating_Maximum_System_Air_Flow_Ratio = 1.0
    sizSys[-1].Preheat_Design_Temperature = 7.0
    sizSys[-1].Preheat_Design_Humidity_Ratio = 0.008
    sizSys[-1].Precool_Design_Temperature = 12.8
    sizSys[-1].Precool_Design_Humidity_Ratio = 0.008
    sizSys[-1].Central_Cooling_Design_Supply_Air_Temperature = 12.8
    sizSys[-1].Central_Heating_Design_Supply_Air_Temperature = 12.8
    sizSys[-1].Type_of_Zone_Sum_to_Use = 'Coincident'
    sizSys[-1].Hundred_Percent_Outdoor_Air_in_Cooling = 'Yes'
    sizSys[-1].Hundred_Percent_Outdoor_Air_in_Heating = 'Yes'
    sizSys[-1].Central_Cooling_Design_Supply_Air_Humidity_Ratio = 0.0085
    sizSys[-1].Central_Heating_Design_Supply_Air_Humidity_Ratio = 0.008
    sizSys[-1].Cooling_Supply_Air_Flow_Rate_Method = 'DesignDay'
    sizSys[-1].Cooling_Supply_Air_Flow_Rate = 0
    sizSys[-1].Heating_Supply_Air_Flow_Rate_Method = 'DesignDay'
    sizSys[-1].Heating_Supply_Air_Flow_Rate = 0
    # Construct the DOAS system
    loopname = "DOAS"
    sizZones = idfVar.idfobjects['Sizing:Zone'.upper()]
    demandSide = [z.Zone_or_ZoneList_Name for z in sizZones]
# MJW suggested eliminating DOAS In Branch and DOAS Out Branch but makeairloop can't work that way
# so will need to remove components after the fact.
#    supplySide = ['DOAS Air Loop Main Branch',] # supply side of the loop
    supplySide = ['DOAS In Branch',['DOAS Air Loop Main Branch',],'DOAS Out Branch'] # supply side of the loop
    doasLoop = hvacbuilder.makeairloop(idfVar, loopname, supplySide, demandSide)
    doasAirLoop = idfVar.getobject('AIRLOOPHVAC', loopname)
    #  Controller:WaterCoil
    dCntrlCoil = idfVar.newidfobject("Controller:WaterCoil".upper(), 'DOAS HeatC Controller')
    dCntrlCoil.Control_Variable = 'Temperature'
    dCntrlCoil.Action = 'Normal'
    dCntrlCoil.Actuator_Variable = 'Flow'
    dCntrlCoil.Sensor_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    dCntrlCoil.Actuator_Node_Name = 'DOAS HeatCoilDemand Inlet Node'
    dCntrlCoil.Controller_Convergence_Tolerance = 0.0001
    dCntrlCoil.Maximum_Actuated_Flow = 'AUTOSIZE'
    dCntrlCoil.Minimum_Actuated_Flow = 0.0
    #  AirLoopHVAC:ControllerList
    dAirLpHvCntrlLstWtr = idfVar.newidfobject("AirLoopHVAC:ControllerList".upper(), 'DOAS controllers')
    dAirLpHvCntrlLstWtr.Controller_1_Object_Type = 'Controller:WaterCoil'
    dAirLpHvCntrlLstWtr.Controller_1_Name = dCntrlCoil.Name
    #  AIRLOOPHVAC
    doasAirLoop = idfVar.getobject('AIRLOOPHVAC', loopname)
    doasAirLoop.Controller_List_Name = dAirLpHvCntrlLstWtr.Name
    doasAirLoop.Design_Supply_Air_Flow_Rate = 'Autosize'
    if calledFrom == 'HS18_RadDOAS':
        # preprocess the ZoneHVAC:LowTemperatureRadiant:VariableFlow to make a dictionary for each zone holding a list of radiant heating/cooling surfaces
        znLtRadVaris = idfVar.idfobjects['ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper()]
        znToRadName = {}
        allZnRadNames = []
        for znLtRadVari in znLtRadVaris:
            if znLtRadVari.Name not in allZnRadNames:
                if znLtRadVari.Zone_Name in znToRadName:
                    znToRadName[znLtRadVari.Zone_Name].append(znLtRadVari.Name,)
                else:
                    znToRadName[znLtRadVari.Zone_Name] = [znLtRadVari.Name,]
                allZnRadNames.append(znLtRadVari.Name)
        # add zone ZoneHVAC:LowTemperatureRadiant:VariableFlow to each ZoneHVAC:EquipmentList
        zhEquipLists = idfVar.idfobjects['ZoneHVAC:EquipmentList'.upper()]
        for zhEquipList in zhEquipLists:
            for sizZone in sizZones:
                #if sizZone.Zone_or_ZoneList_Name in zhEquipList.Zone_Equipment_1_Name:
                if (sizZone.Zone_or_ZoneList_Name + 'DirectAir') == zhEquipList.Zone_Equipment_1_Name:
                    curList = znToRadName[sizZone.Zone_or_ZoneList_Name]
                    for i, v in enumerate(curList):
                        appendFieldValue(zhEquipList,'ZoneHVAC:LowTemperatureRadiant:VariableFlow')  #Zone_Equipment_X_Object_Type
                        appendFieldValue(zhEquipList,v)  #Zone_Equipment_X_Name
                        appendFieldValue(zhEquipList, i + 2) #Zone_Equipment_X_Cooling_Sequence
                        appendFieldValue(zhEquipList, i + 2) #Zone_Equipment_X_Heating_or_NoLoad_Sequence
    dAirLpHvOAsys = idfVar.newidfobject("AirLoopHVAC:OutdoorAirSystem".upper(), 'DOAS_OA')
    #  CoilSystem:Cooling:DX
    dCoilSysDX = idfVar.newidfobject("CoilSystem:Cooling:DX".upper(), 'DOAS_CoolC')
    dCoilSysDX.Availability_Schedule_Name = 'qqAlways_1'
    dCoilSysDX.DX_Cooling_Coil_System_Inlet_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    dCoilSysDX.DX_Cooling_Coil_System_Outlet_Node_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    dCoilSysDX.DX_Cooling_Coil_System_Sensor_Node_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    dCoilSysDX.Cooling_Coil_Object_Type = 'Coil:Cooling:DX:SingleSpeed'
    dCoilSysDX.Cooling_Coil_Name = 'DOAS_CoolC DXCoil'
#    dCoilSysDX.Use_Outdoor_Air_DX_Cooling_Coil = 'Yes' #seems to use more energy
    dCoilSysDX.Use_Outdoor_Air_DX_Cooling_Coil = 'No'
    #  Coil:Heating:Water
    dCoilHtWtr = idfVar.newidfobject("Coil:Heating:Water".upper(), 'DOAS_HeatC')
    dCoilHtWtr.Availability_Schedule_Name = fanScheduleName
    dCoilHtWtr.UFactor_Times_Area_Value = 'AUTOSIZE'
    dCoilHtWtr.Maximum_Water_Flow_Rate = 'AUTOSIZE'
    dCoilHtWtr.Water_Inlet_Node_Name = 'DOAS HeatCoilDemand Inlet Node'
    dCoilHtWtr.Water_Outlet_Node_Name = 'DOAS HeatCoilDemand Outlet Node'
    dCoilHtWtr.Air_Inlet_Node_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    dCoilHtWtr.Air_Outlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    dCoilHtWtr.Performance_Input_Method = 'UFactorTimesAreaAndDesignWaterFlowRate'
    dCoilHtWtr.Rated_Capacity = 'AUTOSIZE'
    dCoilHtWtr.Rated_Inlet_Water_Temperature = 45
    dCoilHtWtr.Rated_Inlet_Air_Temperature = 12.8
    dCoilHtWtr.Rated_Outlet_Water_Temperature = 35
    dCoilHtWtr.Rated_Outlet_Air_Temperature = 32
    dCoilHtWtr.Rated_Ratio_for_Air_and_Water_Convection = ''
    #  Fan:ConstantVolume
    dFanCV = idfVar.newidfobject("Fan:ConstantVolume".upper(), 'DOAS Fan')
    dFanCV.Availability_Schedule_Name = fanScheduleName
    dFanCV.Fan_Total_Efficiency = 0.75 # 0.88 x 0.95 x 0.897 = 0.7499 rounded to 0.75 # was 0.525
    dFanCV.Pressure_Rise = 622.5
    dFanCV.Maximum_Flow_Rate = 'AUTOSIZE'
    dFanCV.Motor_Efficiency = 0.897 # was 0.875 now 0.875 + 0.022
    dFanCV.Motor_In_Airstream_Fraction = 1.0
    dFanCV.Air_Inlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    dFanCV.Air_Outlet_Node_Name = 'DOAS Supply Equipment Outlet Node'
    doasListOfComp = [dAirLpHvOAsys,dCoilSysDX,dCoilHtWtr,dFanCV]
    mainSupplyBranch = idfVar.getobject('BRANCH', 'DOAS Air Loop Main Branch') # args are (key, name)
    # The following line causes an Eppy error.
    #newDOASsupplyBranch = hvacbuilder.replacebranch(idfVar, doasLoop, mainSupplyBranch, doasListOfComp, fluid='Air')
    # The following still causes an Eppy error
    #testDuct = idfVar.newidfobject('Duct'.upper(),"testDuct")
    #listofcomponents = [testDuct,]
    #newDOASsupplyBranch = hvacbuilder.replacebranch(idfVar, doasLoop, mainSupplyBranch, listofcomponents, fluid='Air')
    #begin workaround
    mainSupplyBranch.Maximum_Flow_Rate = 'AUTOSIZE'
    mainSupplyBranch.Pressure_Drop_Curve_Name = ''
    mainSupplyBranch.Component_1_Object_Type = 'AirLoopHVAC:OutdoorAirSystem'
    mainSupplyBranch.Component_1_Name = 'DOAS_OA'
    mainSupplyBranch.Component_1_Inlet_Node_Name = 'DOAS Supply Equipment Inlet Node'
    mainSupplyBranch.Component_1_Outlet_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    mainSupplyBranch.Component_1_Branch_Control_Type = 'Passive'
    mainSupplyBranch.Component_2_Object_Type = 'CoilSystem:Cooling:DX'
    mainSupplyBranch.Component_2_Name = 'DOAS_CoolC'
    mainSupplyBranch.Component_2_Inlet_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    mainSupplyBranch.Component_2_Outlet_Node_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    mainSupplyBranch.Component_2_Branch_Control_Type = 'Passive'
    mainSupplyBranch.Component_3_Object_Type = 'Coil:Heating:Water'
    mainSupplyBranch.Component_3_Name = 'DOAS_HeatC'
    mainSupplyBranch.Component_3_Inlet_Node_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    mainSupplyBranch.Component_3_Outlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    mainSupplyBranch.Component_3_Branch_Control_Type = 'Passive'
    mainSupplyBranch.Component_4_Object_Type = 'Fan:ConstantVolume'
    mainSupplyBranch.Component_4_Name = 'DOAS Fan'
    mainSupplyBranch.Component_4_Inlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    mainSupplyBranch.Component_4_Outlet_Node_Name = 'DOAS Supply Equipment Outlet Node'
    mainSupplyBranch.Component_4_Branch_Control_Type = 'Active'
    mainDuct = idfVar.getobject('DUCT','DOAS Air Loop Main Branch_duct')
    idfVar.removeidfobject(mainDuct)
    #end workaround

    # make inlet and outlet DOAS branches have autosized flow rates
    #doasInBranch = idfVar.getobject('BRANCH', 'DOAS In Branch')
    #doasInBranch.Maximum_Flow_Rate = 'autosize'
    #doasOutBranch = idfVar.getobject('BRANCH', 'DOAS Out Branch')
    #doasOutBranch.Maximum_Flow_Rate = 'autosize'


    #complete the AirLoopHVAC:OutdoorAirSystem and related objects
    dAirLpHvCntrlLst = idfVar.newidfobject("AirLoopHVAC:ControllerList".upper(), 'DOAS_OA_Controllers')
    dAirLpHvOAsys.Controller_List_Name = dAirLpHvCntrlLst.Name
    #  Controller:OutdoorAir
    dCntrlOA = idfVar.newidfobject("Controller:OutdoorAir".upper(), 'DOAS_OA_Controller')
    dCntrlOA.Relief_Air_Outlet_Node_Name = 'DOAS_OARelief Node'
    dCntrlOA.Return_Air_Node_Name = 'DOAS Supply Equipment Inlet Node'
    dCntrlOA.Mixed_Air_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    dCntrlOA.Actuator_Node_Name = 'DOAS_OAInlet Node'
    dCntrlOA.Minimum_Outdoor_Air_Flow_Rate = 'autosize'
    dCntrlOA.Maximum_Outdoor_Air_Flow_Rate = 'autosize'
    dCntrlOA.Economizer_Control_Type = 'DifferentialDryBulb'
    dCntrlOA.Economizer_Control_Action_Type = 'MinimumFlowWithBypass' # was 'ModulateFlow'
    dCntrlOA.Economizer_Maximum_Limit_Dry_Bulb_Temperature = ''
    dCntrlOA.Economizer_Maximum_Limit_Enthalpy = ''
    dCntrlOA.Economizer_Maximum_Limit_Dewpoint_Temperature = ''
    dCntrlOA.Electronic_Enthalpy_Limit_Curve_Name = ''
    dCntrlOA.Economizer_Minimum_Limit_Dry_Bulb_Temperature = 12
    dCntrlOA.Lockout_Type = 'NoLockout'
    dCntrlOA.Minimum_Limit_Type = 'FixedMinimum'
    sMinOADamp = idfVar.newidfobject('Schedule:Compact'.upper(),'qqMinOA_MotorizedDamper_Sched')
    sMinOADamp.Schedule_Type_Limits_Name = 'FRACTION'
    sMinOADamp.Field_1 = 'Through: 12/31'
    sMinOADamp.Field_2 = 'For: Weekdays SummerDesignDay'
    sMinOADamp.Field_3 = 'Until: 07:00'
    sMinOADamp.Field_4 = 0.0
    sMinOADamp.Field_5 = 'Until: 22:00'
    sMinOADamp.Field_6 = 1.0
    sMinOADamp.Field_7 = 'Until: 24:00'
    sMinOADamp.Field_8 = 0.0
    sMinOADamp.Field_9 = 'For: Saturday WinterDesignDay'
    sMinOADamp.Field_10 = 'Until: 07:00'
    sMinOADamp.Field_11 = 0.0
    sMinOADamp.Field_12 = 'Until: 18:00'
    sMinOADamp.Field_13 = 1.0
    sMinOADamp.Field_14 = 'Until: 24:00'
    sMinOADamp.Field_15 = 0.0
    sMinOADamp.Field_16 = 'For: Sunday Holidays AllOtherDays'
    sMinOADamp.Field_17 = 'Until: 24:00'
    sMinOADamp.Field_18 = 0.0
    dCntrlOA.Minimum_Outdoor_Air_Schedule_Name = sMinOADamp.Name
    dAirLpHvCntrlLst.Controller_1_Name = dCntrlOA.Name
    dAirLpHvCntrlLst.Controller_1_Object_Type = 'Controller:OutdoorAir'
    #  AirLoopHVAC:OutdoorAirSystem:EquipmentList
    dAirLpHvOAsysEqpLst = idfVar.newidfobject("AirLoopHVAC:OutdoorAirSystem:EquipmentList".upper(), 'DOAS_OA_Equipment')
    dAirLpHvOAsys.Outdoor_Air_Equipment_List_Name = dAirLpHvOAsysEqpLst.Name
    #  HeatExchanger:AirToAir:SensibleAndLatent
    dhxA2ASensLat = idfVar.newidfobject("HeatExchanger:AirToAir:SensibleAndLatent".upper(), 'DOAS Heat Recovery')
    dAirLpHvOAsysEqpLst.Component_1_Object_Type = 'HeatExchanger:AirToAir:SensibleAndLatent'
    dAirLpHvOAsysEqpLst.Component_1_Name = dhxA2ASensLat.Name
    addAlways1(idfVar)
    dhxA2ASensLat.Availability_Schedule_Name = fanScheduleName
    dhxA2ASensLat.Nominal_Supply_Air_Flow_Rate = 'autosize'
    dhxA2ASensLat.Sensible_Effectiveness_at_100_Heating_Air_Flow = 0.80
    dhxA2ASensLat.Latent_Effectiveness_at_100_Heating_Air_Flow = 0.78
    dhxA2ASensLat.Sensible_Effectiveness_at_75_Heating_Air_Flow = 0.84
    dhxA2ASensLat.Latent_Effectiveness_at_75_Heating_Air_Flow = 0.81
    dhxA2ASensLat.Sensible_Effectiveness_at_100_Cooling_Air_Flow = 0.80
    dhxA2ASensLat.Latent_Effectiveness_at_100_Cooling_Air_Flow = 0.74
    dhxA2ASensLat.Sensible_Effectiveness_at_75_Cooling_Air_Flow = 0.84
    dhxA2ASensLat.Latent_Effectiveness_at_75_Cooling_Air_Flow = 0.82
    dhxA2ASensLat.Supply_Air_Inlet_Node_Name = 'DOAS_OAInlet Node'
    dhxA2ASensLat.Supply_Air_Outlet_Node_Name = 'DOAS Heat Recovery Outlet Node'
    dhxA2ASensLat.Exhaust_Air_Inlet_Node_Name = 'DOAS_OARelief Node'
    dhxA2ASensLat.Exhaust_Air_Outlet_Node_Name = 'DOAS Heat Recovery Secondary Outlet Node'
    dhxA2ASensLat.Nominal_Electric_Power = 1412.5325
    dhxA2ASensLat.Supply_Air_Outlet_Temperature_Control = 'Yes'
    dhxA2ASensLat.Heat_Exchanger_Type = 'Rotary'
    dhxA2ASensLat.Frost_Control_Type = 'ExhaustOnly'
    dhxA2ASensLat.Threshold_Temperature = -23.3
    dhxA2ASensLat.Initial_Defrost_Time_Fraction = 0.167
    dhxA2ASensLat.Rate_of_Defrost_Time_Fraction_Increase = 1.44
    #  OutdoorAir:Mixer
    dOAmxr = idfVar.newidfobject("OutdoorAir:Mixer".upper(), 'DOAS_OAMixing Box')
    dAirLpHvOAsysEqpLst.Component_2_Object_Type = 'OutdoorAir:Mixer'
    dAirLpHvOAsysEqpLst.Component_2_Name = dOAmxr.Name
    dOAmxr.Mixed_Air_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    dOAmxr.Outdoor_Air_Stream_Node_Name = 'DOAS Heat Recovery Outlet Node'
    dOAmxr.Relief_Air_Stream_Node_Name = 'DOAS_OARelief Node'
    dOAmxr.Return_Air_Stream_Node_Name = 'DOAS Supply Equipment Inlet Node'
    #  AvailabilityManagerAssignmentList
    dAvailManLst = idfVar.newidfobject("AvailabilityManagerAssignmentList".upper(), 'DOAS Availability Manager List')
    dAirLpHvOAsys.Availability_Manager_List_Name = dAvailManLst.Name
    dAvailManLst.Availability_Manager_1_Object_Type = 'AvailabilityManager:Scheduled'
    doasAirLoop.Availability_Manager_List_Name = dAvailManLst.Name
    #  AvailabilityManager:Scheduled
    dAvailManSchd = idfVar.newidfobject("AvailabilityManager:Scheduled".upper(), 'DOAS Availability Manager')
    dAvailManLst.Availability_Manager_1_Name = dAvailManSchd.Name
    dAvailManSchd.Schedule_Name = fanScheduleName
    #  Curve:Biquadratic (DOAS DX Cooling Coil Cap-FT)
    dxCapFt = idfVar.newidfobject("Curve:Biquadratic".upper(), 'DOAS DX Cooling Coil Cap-FT')
    dxCapFt.Coefficient1_Constant = 0.942587793
    dxCapFt.Coefficient2_x = 0.009543347
    dxCapFt.Coefficient3_x2 = 0.00068377
    dxCapFt.Coefficient4_y = -0.011042676
    dxCapFt.Coefficient5_y2 = 0.000005249
    dxCapFt.Coefficient6_xy = -0.00000972
    dxCapFt.Minimum_Value_of_x = 12.77778
    dxCapFt.Maximum_Value_of_x = 23.88889
    dxCapFt.Minimum_Value_of_y = 23.88889
    dxCapFt.Maximum_Value_of_y = 46.11111
    #  Curve:Quadratic (DOAS DX Cooling Coil Cap-FF)
    dxCapFF = idfVar.newidfobject("Curve:Quadratic".upper(), 'DOAS DX Cooling Coil Cap-FF')
    dxCapFF.Coefficient1_Constant = 0.8
    dxCapFF.Coefficient2_x = 0.2
    dxCapFF.Coefficient3_x2 = 0.0
    dxCapFF.Minimum_Value_of_x = 0.5
    dxCapFF.Maximum_Value_of_x = 1.5
    #  Curve:Biquadratic  (DOAS DX Cooling Coil EIR-FT)
    dxEirFt = idfVar.newidfobject("Curve:Biquadratic".upper(), 'DOAS DX Cooling Coil EIR-FT')
    dxEirFt.Coefficient1_Constant = 0.342414409
    dxEirFt.Coefficient2_x = 0.034885008
    dxEirFt.Coefficient3_x2 = -0.0006237
    dxEirFt.Coefficient4_y = 0.004977216
    dxEirFt.Coefficient5_y2 = 0.000437951
    dxEirFt.Coefficient6_xy = -0.000728028
    dxEirFt.Minimum_Value_of_x = 12.77778
    dxEirFt.Maximum_Value_of_x = 23.88889
    dxEirFt.Minimum_Value_of_y = 23.88889
    dxEirFt.Maximum_Value_of_y = 46.11111
    #  Curve:Quadratic (DOAS DX Cooling Coil EIR-FF)
    dxEirFF = idfVar.newidfobject("Curve:Quadratic".upper(), 'DOAS DX Cooling Coil EIR-FF')
    dxEirFF.Coefficient1_Constant = 1.1552
    dxEirFF.Coefficient2_x = -0.1808
    dxEirFF.Coefficient3_x2 = 0.0256
    dxEirFF.Minimum_Value_of_x = 0.5
    dxEirFF.Maximum_Value_of_x = 1.5
    # Curve:Quadratic (DOAS DX Cooling Coil PLF-FPLR)
    dxEirFplr = idfVar.newidfobject("Curve:Quadratic".upper(), 'DOAS DX Cooling Coil PLF-FPLR')
    dxEirFplr.Coefficient1_Constant = 0.85
    dxEirFplr.Coefficient2_x = 0.15
    dxEirFplr.Coefficient3_x2 = 0.0
    dxEirFplr.Minimum_Value_of_x = 0.0
    dxEirFplr.Maximum_Value_of_x = 1.0
    #  Coil:Cooling:DX:SingleSpeed
    dClDXss = idfVar.newidfobject('Coil:Cooling:DX:SingleSpeed'.upper(),"DOAS_CoolC DXCoil")
    dClDXss.Availability_Schedule_Name = fanScheduleName
    dClDXss.Gross_Rated_Total_Cooling_Capacity = 'autosize'
    dClDXss.Gross_Rated_Sensible_Heat_Ratio = 'autosize'
    dClDXss.Gross_Rated_Cooling_COP = 4.97 #consistent with HCE16-DXcool - medium lennox  # was 3.89871613882748  #not sure why the PNL example file has so many digits of precision
    dClDXss.Rated_Air_Flow_Rate = 'autosize'
    dClDXss.Rated_Evaporator_Fan_Power_Per_Volume_Flow_Rate = ''
    dClDXss.Air_Inlet_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    dClDXss.Air_Outlet_Node_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    dClDXss.Total_Cooling_Capacity_Function_of_Temperature_Curve_Name = dxCapFt.Name
    dClDXss.Total_Cooling_Capacity_Function_of_Flow_Fraction_Curve_Name = dxCapFF.Name
    dClDXss.Energy_Input_Ratio_Function_of_Temperature_Curve_Name = dxEirFt.Name
    dClDXss.Energy_Input_Ratio_Function_of_Flow_Fraction_Curve_Name = dxEirFF.Name
    dClDXss.Part_Load_Fraction_Correlation_Curve_Name = dxEirFplr.Name
    dClDXss.Nominal_Time_for_Condensate_Removal_to_Begin = 0
    dClDXss.Ratio_of_Initial_Moisture_Evaporation_Rate_and_Steady_State_Latent_Capacity = 0
    dClDXss.Maximum_Cycling_Rate = 0
    dClDXss.Latent_Capacity_Time_Constant = 0
    dClDXss.Condenser_Air_Inlet_Node_Name = ''
    dClDXss.Condenser_Type = 'AirCooled'
    dClDXss.Evaporative_Condenser_Effectiveness = 0
    dClDXss.Evaporative_Condenser_Air_Flow_Rate = ''
    dClDXss.Evaporative_Condenser_Pump_Rated_Power_Consumption = 0
    dClDXss.Crankcase_Heater_Capacity = 0
    dClDXss.Maximum_Outdoor_DryBulb_Temperature_for_Crankcase_Heater_Operation = 10
    # NodeList
    dOAnodeLst = idfVar.newidfobject('NodeList'.upper(),"DOAS_CoolC DXCoil")
    dOAnodeLst.Node_1_Name = 'DOAS_OAInlet Node'
    #  OutdoorAir:NodeList
    dOutAirNodeLst = idfVar.newidfobject('OutdoorAir:NodeList'.upper())
    dOutAirNodeLst.Node_or_NodeList_Name_1 = dOAnodeLst.Node_1_Name
    #  SetpointManager:OutdoorAirPretreat
    dStPtManOApre = idfVar.newidfobject('SetpointManager:OutdoorAirPretreat'.upper(),"DOAS Heat Exhchanger Supply Air Temp Manager")
    dStPtManOApre.Control_Variable = 'Temperature'
    dStPtManOApre.Minimum_Setpoint_Temperature = -99
    dStPtManOApre.Maximum_Setpoint_Temperature = 99
    dStPtManOApre.Minimum_Setpoint_Humidity_Ratio =  0.00001
    dStPtManOApre.Maximum_Setpoint_Humidity_Ratio = 1.0
    dStPtManOApre.Reference_Setpoint_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    dStPtManOApre.Mixed_Air_Stream_Node_Name = 'DOAS_OA-DOAS_CoolCNode'
    dStPtManOApre.Outdoor_Air_Stream_Node_Name = 'DOAS_OAInlet Node'
    dStPtManOApre.Return_Air_Stream_Node_Name = 'DOAS Supply Equipment Inlet Node'
    dStPtManOApre.Setpoint_Node_or_NodeList_Name = 'DOAS Heat Recovery Outlet Node'
    #  SETPOINTMANAGER:MIXEDAIR (DOAS_CoolC MixedAir Manager)
    dCoolCsetPtManMixAir = idfVar.newidfobject('SetpointManager:MixedAir'.upper(),"DOAS_CoolC MixedAir Manager")
    dCoolCsetPtManMixAir.Control_Variable = 'Temperature'
    dCoolCsetPtManMixAir.Reference_Setpoint_Node_Name = 'DOAS Supply Equipment Outlet Node'
    dCoolCsetPtManMixAir.Fan_Inlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    dCoolCsetPtManMixAir.Fan_Outlet_Node_Name = 'DOAS Supply Equipment Outlet Node'
    dCoolCsetPtManMixAir.Setpoint_Node_or_NodeList_Name = 'DOAS_CoolC-DOAS_HeatCNode'
    #  SETPOINTMANAGER:MIXEDAIR (DOAS_OAMixed Air Temp Manager)
    dOAmixSetPtManMixAir = idfVar.newidfobject('SetpointManager:MixedAir'.upper(),"DOAS_OAMixed Air Temp Manager")
    dOAmixSetPtManMixAir.Control_Variable = 'Temperature'
    dOAmixSetPtManMixAir.Reference_Setpoint_Node_Name = 'DOAS Supply Equipment Outlet Node'
    dOAmixSetPtManMixAir.Fan_Inlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    dOAmixSetPtManMixAir.Fan_Outlet_Node_Name = 'DOAS Supply Equipment Outlet Node'
    dOAmixSetPtManMixAir.Setpoint_Node_or_NodeList_Name = 'DOAS_OA-DOAS_CoolCNode'
    #  SETPOINTMANAGER:MIXEDAIR (DOAS_HeatC MixedAir Manager)
    dHeatCsetPtManMixAir = idfVar.newidfobject('SetpointManager:MixedAir'.upper(),"DOAS_HeatC MixedAir Manager")
    dHeatCsetPtManMixAir.Control_Variable = 'Temperature'
    dHeatCsetPtManMixAir.Reference_Setpoint_Node_Name = 'DOAS Supply Equipment Outlet Node'
    dHeatCsetPtManMixAir.Fan_Inlet_Node_Name = 'DOAS_HeatC-DOAS FanNode'
    dHeatCsetPtManMixAir.Fan_Outlet_Node_Name = 'DOAS Supply Equipment Outlet Node'
    dHeatCsetPtManMixAir.Setpoint_Node_or_NodeList_Name = 'DOAS_HeatC-DOAS FanNode'
    #  SetpointManager:OutdoorAirReset
    setPtManReset = idfVar.newidfobject('SetpointManager:OutdoorAirReset'.upper(),"DOAS SAT setpoint")
    setPtManReset.Control_Variable = 'Temperature'
    setPtManReset.Setpoint_at_Outdoor_Low_Temperature = 20
    setPtManReset.Outdoor_Low_Temperature = 10
    setPtManReset.Setpoint_at_Outdoor_High_Temperature = 17
    setPtManReset.Outdoor_High_Temperature = 18.0
    setPtManReset.Setpoint_Node_or_NodeList_Name = 'DOAS Supply Equipment Outlet Node'
    #begin workaround related to removing in branch and out branch
    newInNodeName = 'DOAS Supply Inlet'
    oldInNodeName = 'DOAS Supply Equipment Inlet Node'
    newOutNodeName = 'DOAS Supply Outlet'
    oldOutNodeName = 'DOAS Supply Equipment Outlet Node'
    dFanCV.Air_Outlet_Node_Name = newOutNodeName
    dCntrlOA.Return_Air_Node_Name = newInNodeName
    doasAirLoop.Connector_List_Name = ''
    dOAmxr.Return_Air_Stream_Node_Name = newInNodeName
    mainSupplyBranch.Component_1_Inlet_Node_Name = newInNodeName
    mainSupplyBranch.Component_4_Outlet_Node_Name = newOutNodeName
    doasInBranch = idfVar.getobject('BRANCH', 'DOAS In Branch')
    idfVar.removeidfobject(doasInBranch)
    doasOutBranch = idfVar.getobject('BRANCH', 'DOAS Out Branch')
    idfVar.removeidfobject(doasOutBranch)
    brLstOrig = idfVar.getobject('BRANCHLIST', 'DOAS Branches')
    idfVar.removeidfobject(brLstOrig)
    brListRev = idfVar.newidfobject('BRANCHLIST', 'DOAS Branches')
    brListRev.Name = 'DOAS Branches'
    brListRev.Branch_1_Name = 'DOAS Air Loop Main Branch'
    cnctSpltr = idfVar.getobject('CONNECTOR:SPLITTER', 'DOAS_supply_splitter')
    idfVar.removeidfobject(cnctSpltr)
    cnctMxr = idfVar.getobject('CONNECTOR:MIXER', 'DOAS_supply_mixer')
    idfVar.removeidfobject(cnctMxr)
    cnctLst = idfVar.getobject('CONNECTORLIST', 'DOAS Connectors')
    idfVar.removeidfobject(cnctLst)
    ductIn = idfVar.getobject('DUCT', 'DOAS In Branch_duct')
    idfVar.removeidfobject(ductIn)
    ductOut = idfVar.getobject('DUCT', 'DOAS Out Branch_duct')
    idfVar.removeidfobject(ductOut)
    setPtManReset.Setpoint_Node_or_NodeList_Name = newOutNodeName
    dCoolCsetPtManMixAir.Reference_Setpoint_Node_Name = newOutNodeName
    dCoolCsetPtManMixAir.Fan_Outlet_Node_Name = newOutNodeName
    dOAmixSetPtManMixAir.Reference_Setpoint_Node_Name = newOutNodeName
    dOAmixSetPtManMixAir.Fan_Outlet_Node_Name = newOutNodeName
    dHeatCsetPtManMixAir.Reference_Setpoint_Node_Name = newOutNodeName
    dHeatCsetPtManMixAir.Fan_Outlet_Node_Name = newOutNodeName
    dStPtManOApre.Return_Air_Stream_Node_Name = newInNodeName
    #end workaround related to removing in branch and out branch

def addChillBeamAndBaseboard(idfVar):
    zhEqConns = idfVar.idfobjects['ZoneHVAC:EquipmentConnections'.upper()]
    ndLsts = idfVar.idfobjects['NodeList'.upper()]
    ndLstNms = [l.Name for l in ndLsts]
    for zhEqConn in zhEqConns:
        if zhEqConn.Zone_Air_Inlet_Node_or_NodeList_Name not in ndLstNms:
            #NodeList
            curNdLst = idfVar.newidfobject('NodeList'.upper())
            curNdLst.Name = zhEqConn.Zone_Air_Inlet_Node_or_NodeList_Name + '_NdLst'
            curNdLst.Node_1_Name = zhEqConn.Zone_Air_Inlet_Node_or_NodeList_Name
            #ZoneHVAC:EquipmentConnections
            zhEqConn.Zone_Air_Inlet_Node_or_NodeList_Name = curNdLst.Name
        curZnName = zhEqConn.Zone_Name
        # ZoneHVAC:EquipmentList
        curEqLst = idfVar.getobject('ZoneHVAC:EquipmentList'.upper(), zhEqConn.Zone_Conditioning_Equipment_List_Name)
        oldAirTerm = idfVar.getobject(curEqLst.Zone_Equipment_1_Object_Type.upper(),curEqLst.Zone_Equipment_1_Name)
        #idfVar.removeidfobject(oldAirTerm)
        curEqLst.Zone_Equipment_1_Object_Type = 'ZoneHVAC:AirDistributionUnit'
        curEqLst.Zone_Equipment_1_Name = curZnName + '_ATU'
        curEqLst.Zone_Equipment_1_Cooling_Sequence = 1
        curEqLst.Zone_Equipment_1_Heating_or_NoLoad_Sequence = 1
        curEqLst.Zone_Equipment_2_Object_Type = 'ZoneHVAC:Baseboard:Convective:Water'
        curEqLst.Zone_Equipment_2_Name = curZnName + '_BaseBoard'
        curEqLst.Zone_Equipment_2_Cooling_Sequence = 2
        curEqLst.Zone_Equipment_2_Heating_or_NoLoad_Sequence = 2
        # ZoneHVAC:AirDistributionUnit
        curZhAirDistUnit = idfVar.newidfobject('ZoneHVAC:AirDistributionUnit'.upper())
        curZhAirDistUnit.Name = curEqLst.Zone_Equipment_1_Name
        curZhAirDistUnit.Air_Distribution_Unit_Outlet_Node_Name = curNdLst.Node_1_Name
        curZhAirDistUnit.Air_Terminal_Object_Type = 'AirTerminal:SingleDuct:ConstantVolume:CooledBeam'
        curZhAirDistUnit.Air_Terminal_Name = curZnName + '_ChillBeam'
        # AirTerminal:SingleDuct:ConstantVolume:CooledBeam
        curAirTermSdCvCoolBeam = idfVar.newidfobject('AirTerminal:SingleDuct:ConstantVolume:CooledBeam'.upper())
        curAirTermSdCvCoolBeam.Name = curZhAirDistUnit.Air_Terminal_Name
        curAirTermSdCvCoolBeam.Availability_Schedule_Name = 'qqAlways_1'
        curAirTermSdCvCoolBeam.Cooled_Beam_Type = 'Active'
        curAirTermSdCvCoolBeam.Supply_Air_Inlet_Node_Name = curZnName + '_ATU Supply Node'
        curAirTermSdCvCoolBeam.Supply_Air_Outlet_Node_Name = curNdLst.Node_1_Name
        curAirTermSdCvCoolBeam.Chilled_Water_Inlet_Node_Name = curZnName + '_ChlWtrNdIn'
        curAirTermSdCvCoolBeam.Chilled_Water_Outlet_Node_Name = curZnName + '_ChlWtrNdOut'

# tried this to see if connected to crash but was not
#        curAirTermSdCvCoolBeam.Supply_Air_Volumetric_Flow_Rate = ''
#        curAirTermSdCvCoolBeam.Maximum_Total_Chilled_Water_Volumetric_Flow_Rate = ''
#        curAirTermSdCvCoolBeam.Number_of_Beams = ''
#        curAirTermSdCvCoolBeam.Beam_Length = ''
#        curAirTermSdCvCoolBeam.Design_Inlet_Water_Temperature = ''
#        curAirTermSdCvCoolBeam.Design_Outlet_Water_Temperature = ''
#        curAirTermSdCvCoolBeam.Coil_Surface_Area_per_Coil_Length = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_a = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_n1 = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_n2 = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_n3 = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_a0 = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_K1 = ''
#        curAirTermSdCvCoolBeam.Model_Parameter_n = ''
#        curAirTermSdCvCoolBeam.Coefficient_of_Induction_Kin = ''
#        curAirTermSdCvCoolBeam.Leaving_Pipe_Inside_Diameter = ''

        curAirTermSdCvCoolBeam.Supply_Air_Volumetric_Flow_Rate = 'autosize'
        curAirTermSdCvCoolBeam.Maximum_Total_Chilled_Water_Volumetric_Flow_Rate = 'autosize'
        curAirTermSdCvCoolBeam.Number_of_Beams = 'autosize'
        curAirTermSdCvCoolBeam.Beam_Length = 'autosize'
        curAirTermSdCvCoolBeam.Design_Inlet_Water_Temperature = 15 #default
        curAirTermSdCvCoolBeam.Design_Outlet_Water_Temperature = 17 #default
        curAirTermSdCvCoolBeam.Coil_Surface_Area_per_Coil_Length = 5.422 #default
        curAirTermSdCvCoolBeam.Model_Parameter_a = 15.3 #default
        curAirTermSdCvCoolBeam.Model_Parameter_n1 = 0.0 #default
        curAirTermSdCvCoolBeam.Model_Parameter_n2 = 0.84 #default
        curAirTermSdCvCoolBeam.Model_Parameter_n3 = 0.12 #default
        curAirTermSdCvCoolBeam.Model_Parameter_a0 = 0.171 #default
        curAirTermSdCvCoolBeam.Model_Parameter_K1 = 0.0057 #default
        curAirTermSdCvCoolBeam.Model_Parameter_n = 0.4 #default
        curAirTermSdCvCoolBeam.Coefficient_of_Induction_Kin = 'autocalculate'
        curAirTermSdCvCoolBeam.Leaving_Pipe_Inside_Diameter = 0.0145 #default

        # ZoneHVAC:Baseboard:Convective:Water
        curZhBaseBoard = idfVar.newidfobject('ZoneHVAC:Baseboard:Convective:Water'.upper())
        curZhBaseBoard.Name = curZnName + '_BaseBoard'
        curZhBaseBoard.Availability_Schedule_Name = 'qqAlways_1'
        curZhBaseBoard.Inlet_Node_Name = curZnName + '_HotWtrNdIn'
        curZhBaseBoard.Outlet_Node_Name = curZnName + '_HotWtrNdOut'
        curZhBaseBoard.UFactor_Times_Area_Value = 'autosize'
        curZhBaseBoard.Maximum_Water_Flow_Rate = 'autosize'
    # get rid of AirTerminal:SingleDuct:Uncontrolled
    airTermSdUnc = idfVar.idfobjects['AirTerminal:SingleDuct:Uncontrolled'.upper()]
    airTermSdUnc[:] = []
    # modify the design supply air temperature to be more consistent with chilled beam
    sizZones = idfVar.idfobjects['Sizing:Zone'.upper()]
    for sizZone in sizZones:
        sizZone.Zone_Cooling_Design_Supply_Air_Temperature = 16.1 #61F
    return

def fixZoneSplitter(idfVar):
    # fix the AirLoopHVAC:ZoneSplitter - the outlet nodes should match the AirTerminal:SingleDuct:ConstantVolume:CooledBeam inlet node names
    oldAlZnSpltr = idfVar.getobject('AirLoopHVAC:ZoneSplitter'.upper(), 'DOAS Demand Side Splitter')
    # create a new object (work around) so that fields can just be appended
    newAlZnSpltr = idfVar.newidfobject('AirLoopHVAC:ZoneSplitter'.upper())
    newAlZnSpltr.Name = oldAlZnSpltr.Name
    newAlZnSpltr.Inlet_Node_Name = oldAlZnSpltr.Inlet_Node_Name
    airTermSdCvCoolBeams = idfVar.idfobjects['AirTerminal:SingleDuct:ConstantVolume:CooledBeam'.upper()]
    for airTermSdCvCoolBeam in airTermSdCvCoolBeams:
        appendFieldValue(newAlZnSpltr,airTermSdCvCoolBeam.Supply_Air_Inlet_Node_Name)
    idfVar.removeidfobject(oldAlZnSpltr)

def addHotWaterLoop(idfVar,calledFrom):
    #calledFrom can either be 'HS18_RadDOAS'or 'HS59_ChlBeam'
    loopname = "HeatSys1"
    supplyLoop = ['HeatSys1 Supply In Branch', ['HeatSys1 Supply Equipment Branch', 'HeatSys1 Supply Bypass Branch'], 'HeatSys1 Supply Out Branch']
    if calledFrom == 'HS59_ChlBeam':
        znBaseBoards = idfVar.idfobjects['ZoneHVAC:Baseboard:Convective:Water'.upper()]
        demBranches = ['HeatSys1 ' + z.Name for z in znBaseBoards]
    else:
        znLtRadVaris = idfVar.idfobjects['ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper()]
        demBranches = ['HeatSys1 ' + z.Name for z in znLtRadVaris]
    demBranches.append('DOAS Demand Load Branch')
    demandLoop = ['HeatSys1 Demand In Branch', demBranches, 'HeatSys1 Demand Out Branch']
    hotLoop = hvacbuilder.makeplantloop(idfVar, loopname, supplyLoop, demandLoop)
    #
    # as of Eppy r0.464a released 2015-01-13 this problem seems to be fixed so the workaround is no longer necessary
    #
    #found a bug with hvacbuilder.makeplantloop where it does not put the names of the entering or exiting
    #branches in the BRANCHLIST object. This was posted to Eppy github as issue #21
    #until it is fixed the code below is a workaround
    #brLstHotLoopSup = idfVar.getobject('BRANCHLIST', 'HeatSys1 Supply Branchs')
    #prependFieldValue(brLstHotLoopSup,"HeatSys1 Supply In Branch")
    #appendFieldValue(brLstHotLoopSup,"HeatSys1 Supply Out Branch")
    #brLstHotLoopDem = idfVar.getobject('BRANCHLIST', 'HeatSys1 Demand Branchs')
    #prependFieldValue(brLstHotLoopDem,"HeatSys1 Demand In Branch")
    #appendFieldValue(brLstHotLoopDem,"HeatSys1 Demand Out Branch")
    #end of workaround
    hotLoop.Loop_Temperature_Setpoint_Node_Name = 'HeatSys1 Supply Outlet'
    hotLoop.Maximum_Loop_Temperature = 100
    hotLoop.Minimum_Loop_Temperature = 10
    hotLoop.Maximum_Loop_Flow_Rate = 'autosize'
    hotLoop.Minimum_Loop_Flow_Rate = 0
    hotLoop.Plant_Loop_Volume = 'autosize'
    hotLoop.Load_Distribution_Scheme = 'Optimal'
    #  PlantEquipmentOperationSchemes
    pltEqOpSchemes = idfVar.newidfobject("PlantEquipmentOperationSchemes".upper(), 'HeatSys1 Loop Operation Scheme List')
    hotLoop.Plant_Equipment_Operation_Scheme_Name = pltEqOpSchemes.Name
    pltEqOpSchemes.Control_Scheme_1_Object_Type = 'PlantEquipmentOperation:HeatingLoad'
    pltEqOpSchemes.Control_Scheme_1_Schedule_Name = "qqAlways_1"
    #  PlantEquipmentOperation:HeatingLoad
    pltEqOpHtLd = idfVar.newidfobject("PlantEquipmentOperation:HeatingLoad".upper(), 'HeatSys1 Operation Scheme')
    pltEqOpSchemes.Control_Scheme_1_Name = pltEqOpHtLd.Name
    pltEqOpHtLd.Load_Range_1_Lower_Limit = 0.0
    pltEqOpHtLd.Load_Range_1_Upper_Limit = 1000000000000000
    #PlantEquipmentList
    pltEqLstBlr = idfVar.newidfobject("PlantEquipmentList".upper(), 'HeatSys1 Equipment List')
    pltEqOpHtLd.Range_1_Equipment_List_Name = pltEqLstBlr.Name
    pltEqLstBlr.Equipment_1_Object_Type = 'Boiler:HotWater'
    #  Boiler:HotWater
    boilerHW = idfVar.newidfobject("Boiler:HotWater".upper(), 'HeatSys1 Boiler')
    pltEqLstBlr.Equipment_1_Name = boilerHW.Name
    boilerHW.Fuel_Type = 'NATURALGAS'
    boilerHW.Nominal_Capacity = 'autosize'
    boilerHW.Nominal_Thermal_Efficiency = 0.876 # to make consistent with HHE05 - was 0.95
    boilerHW.Efficiency_Curve_Temperature_Evaluation_Variable = 'LeavingBoiler'
    boilerHW.Design_Water_Outlet_Temperature = 81.0
    boilerHW.Design_Water_Flow_Rate = 'autosize'
    boilerHW.Minimum_Part_Load_Ratio = 0.0
    boilerHW.Maximum_Part_Load_Ratio = 1.2
    boilerHW.Optimum_Part_Load_Ratio = 1.0
    boilerHW.Boiler_Water_Inlet_Node_Name = 'HeatSys1 Pump-HeatSys1 BoilerNode'
    boilerHW.Boiler_Water_Outlet_Node_Name = 'HeatSys1 Supply Equipment Outlet Node'
    boilerHW.Water_Outlet_Upper_Temperature_Limit = 95.0
    boilerHW.Boiler_Flow_Mode = 'LeavingSetpointModulated'
    #put boiler on the supply branch
    listForNewBranch = [boilerHW,]
    supEqBranch = idfVar.getobject('BRANCH', 'HeatSys1 Supply Equipment Branch')
    newSupEqBranch = hvacbuilder.replacebranch(idfVar, hotLoop, supEqBranch, listForNewBranch, fluid='Water')
    supPipe = idfVar.getobject('PIPE:ADIABATIC','HeatSys1 Supply Equipment Branch_pipe')
    idfVar.removeidfobject(supPipe)

    # the following is consistent with the boiler measure HHE05
    boilerHW.Normalized_Boiler_Efficiency_Curve_Name = 'qqMeasureBoilerCurveA'
    curveCubics = idfVar.idfobjects['Curve:Cubic'.upper()]
    curveCubicNames = [c.Name.lower() for c in curveCubics]
    if 'qqMeasureBoilerCurveA'.lower() not in curveCubicNames:
        blrCrv = idfVar.newidfobject('Curve:Cubic'.upper())
        blrCrv.Name = 'qqMeasureBoilerCurveA'
        blrCrv.Coefficient1_Constant = 1.158186562
        blrCrv.Coefficient2_x =  -0.158186562
        blrCrv.Coefficient3_x2 = 0.0
        blrCrv.Coefficient4_x3 = 0.0
        blrCrv.Minimum_Value_of_x = 0.1
        blrCrv.Maximum_Value_of_x = 1.0
        blrCrv.Minimum_Curve_Output = 0.0
        blrCrv.Maximum_Curve_Output = 1.0

## the following was the approach used but was changed to be consistent with the boiler curve and boiler baseline.
##    #  Curve:Quadratic
##    curveQuadBlr = idfVar.newidfobject("Curve:Quadratic".upper(), 'qqHeatSys1 Boiler Efficiency Curve')
##    boilerHW.Normalized_Boiler_Efficiency_Curve_Name = curveQuadBlr.Name
##    curveQuadBlr.Coefficient1_Constant = 1.0
##    curveQuadBlr.Coefficient2_x = 0
##    curveQuadBlr.Coefficient3_x2 = 0
##    curveQuadBlr.Minimum_Value_of_x = 0
##    curveQuadBlr.Maximum_Value_of_x = 1.0
    #  SetpointManager:Scheduled
    setPtManSchedHW = idfVar.newidfobject("SetpointManager:Scheduled".upper(), 'HeatSys1 Loop Setpoint Manager')
    setPtManSchedHW.Control_Variable = 'Temperature'
    setPtManSchedHW.Setpoint_Node_or_NodeList_Name = 'HeatSys1 Supply Outlet'
    #  SetpointManager:Scheduled
    setPtManSchedBlr = idfVar.newidfobject("SetpointManager:Scheduled".upper(), 'HeatSys1 Boiler Setpoint Manager')
    setPtManSchedBlr.Control_Variable = 'Temperature'
    setPtManSchedBlr.Setpoint_Node_or_NodeList_Name = 'HeatSys1 Supply Equipment Outlet Node'
    #  Schedule:Compact
    hwTempSchd = idfVar.newidfobject("Schedule:Compact".upper(),'qqHW-Loop-Temp-Schedule')
    setPtManSchedHW.Schedule_Name = hwTempSchd.Name
    setPtManSchedBlr.Schedule_Name = hwTempSchd.Name
    hwTempSchd.Schedule_Type_Limits_Name = "Temperature"
    hwTempSchd.Field_1 = "Through: 12/31"
    hwTempSchd.Field_2 = "For: AllDays"
    hwTempSchd.Field_3 = "Until: 24:00"
    hwTempSchd.Field_4 = "45.0"
    #  Pump:VariableSpeed
    pmpVarSpd = idfVar.newidfobject("Pump:VariableSpeed".upper(),'HeatSys1 Pump')
    pmpVarSpd.Inlet_Node_Name = 'HeatSys1 Supply Inlet Node'
    pmpVarSpd.Outlet_Node_Name = 'HeatSys1 Pump-HeatSys1 BoilerNodeviaConnector'
    pmpVarSpd.Rated_Flow_Rate = 'autosize'
    pmpVarSpd.Rated_Pump_Head = 120000
    pmpVarSpd.Rated_Power_Consumption = 'autosize'
    pmpVarSpd.Motor_Efficiency = 0.9
    pmpVarSpd.Fraction_of_Motor_Inefficiencies_to_Fluid_Stream = 0.0
    pmpVarSpd.Coefficient_1_of_the_Part_Load_Performance_Curve = 0
    pmpVarSpd.Coefficient_2_of_the_Part_Load_Performance_Curve = 1
    pmpVarSpd.Coefficient_3_of_the_Part_Load_Performance_Curve = 0
    pmpVarSpd.Coefficient_4_of_the_Part_Load_Performance_Curve = 0
    pmpVarSpd.Minimum_Flow_Rate = 0.0
    pmpVarSpd.Pump_Control_Type = 'Intermittent'
    #put pump on the supply inlet branch
    listForNewBranch = [pmpVarSpd,]
    supInBranch = idfVar.getobject('BRANCH', 'HeatSys1 Supply In Branch')
    newSupInBranch = hvacbuilder.replacebranch(idfVar, hotLoop, supInBranch, listForNewBranch, fluid='Water')
    supPipe = idfVar.getobject('PIPE:ADIABATIC','HeatSys1 Supply In Branch_pipe')
    idfVar.removeidfobject(supPipe)
    if calledFrom == 'HS59_ChlBeam':
        #construct demand side of loop
        for znBaseBoard in znBaseBoards:
            oldBranch = idfVar.getobject('BRANCH','HeatSys1 ' + znBaseBoard.Name)
            newList = [znBaseBoard,]
            newCoilBranch = hvacbuilder.replacebranch(idfVar, hotLoop, oldBranch, newList, fluid='Water')
            demPipe = idfVar.getobject('PIPE:ADIABATIC','HeatSys1 ' + znBaseBoard.Name + '_pipe')
            idfVar.removeidfobject(demPipe)
    else:
        znLtRadVaris = idfVar.idfobjects['ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper()]
        for znLtRadVari in znLtRadVaris:
            oldBranch = idfVar.getobject('BRANCH','HeatSys1 ' + znLtRadVari.Name)
            newList = [znLtRadVari,]
            newCoilBranch = hvacbuilder.replacebranch(idfVar, hotLoop, oldBranch, newList, fluid='Water')
            demPipe = idfVar.getobject('PIPE:ADIABATIC','HeatSys1 ' + znLtRadVari.Name + '_pipe')
            idfVar.removeidfobject(demPipe)
    # also need to fix the DOAS heating coil on the demand side
    oldBranch = idfVar.getobject('BRANCH','DOAS Demand Load Branch')
    dCoilHtWtr = idfVar.getobject("Coil:Heating:Water".upper(), 'DOAS_HeatC')
    newList = [dCoilHtWtr,]
    newCoilBranch = hvacbuilder.replacebranch(idfVar, hotLoop, oldBranch, newList, fluid='Water')
    demPipe = idfVar.getobject('PIPE:ADIABATIC','DOAS Demand Load Branch_pipe')
    idfVar.removeidfobject(demPipe)
    # Sizing:Plant
    sizPlantHeat = idfVar.newidfobject("Sizing:Plant".upper())
    sizPlantHeat.Plant_or_Condenser_Loop_Name = 'HeatSys1'
    sizPlantHeat.Loop_Type = 'Heating'
    sizPlantHeat.Design_Loop_Exit_Temperature = 45
    sizPlantHeat.Loop_Design_Temperature_Difference = 11.0
    if calledFrom == 'HS18_RadDOAS':
        statSetPtDualSetPts = idfVar.idfobjects['ThermostatSetpoint:DualSetpoint'.upper()]
        for statSetPtDualSetPt in statSetPtDualSetPts:
            if statSetPtDualSetPt.Heating_Setpoint_Temperature_Schedule_Name != 'OR_HTGSETP_SCH':
                #statSetPtDualSetPt.Heating_Setpoint_Temperature_Schedule_Name = 'qqHtgSetP_Sch'
                statSetPtDualSetPt.Heating_Setpoint_Temperature_Schedule_Name = 'qqRadiantHeatingSetpoints'
                statSetPtDualSetPt.Cooling_Setpoint_Temperature_Schedule_Name = 'qqRadiantCoolingSetpoints'

def addChilledWaterLoop(idfVar,calledFrom):
    #calledFrom can either be 'HS18_RadDOAS'or 'HS59_ChlBeam'
    loopname = "CoolSys1"
    supplyLoop = ['CoolSys1 Supply Inlet Branch', ['CoolSys1 Supply Equipment Branch 1', 'CoolSys1 Supply Bypass Branch'], 'CoolSys1 Supply Outlet Branch']
    if calledFrom == 'HS59_ChlBeam':
        alSdHvCooledBeams = idfVar.idfobjects['AirTerminal:SingleDuct:ConstantVolume:CooledBeam'.upper()]
        demBranches = ['CoolSys1 ' + z.Name for z in alSdHvCooledBeams]
    else:
        znLtRadVaris = idfVar.idfobjects['ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper()]
        demBranches = ['CoolSys1 ' + z.Name for z in znLtRadVaris]
    demandLoop = ['CoolSys1 Demand Inlet Branch', demBranches, 'CoolSys1 Demand Outlet Branch']
    chillLoop = hvacbuilder.makeplantloop(idfVar, loopname, supplyLoop, demandLoop)
    #
    # as of Eppy r0.464a released 2015-01-13 this problem seems to be fixed so the workaround is no longer necessary
    #
    #found a bug with hvacbuilder.makeplantloop where it does not put the names of the entering or exiting
    #branches in the BRANCHLIST object. This was posted to Eppy github as issue #21
    #until it is fixed the code below is a workaround
    #brLstChillLoopSup = idfVar.getobject('BRANCHLIST', 'CoolSys1 Supply Branchs')
    #prependFieldValue(brLstChillLoopSup,"CoolSys1 Supply Inlet Branch")
    #appendFieldValue(brLstChillLoopSup,"CoolSys1 Supply Outlet Branch")
    #brLstChillLoopDem = idfVar.getobject('BRANCHLIST', 'CoolSys1 Demand Branchs')
    #prependFieldValue(brLstChillLoopDem,"CoolSys1 Demand Inlet Branch")
    #appendFieldValue(brLstChillLoopDem,"CoolSys1 Demand Outlet Branch")
    #end of workaround
    chillLoop.Loop_Temperature_Setpoint_Node_Name = 'CoolSys1 Supply Outlet'
    chillLoop.Maximum_Loop_Temperature = 98.0
    chillLoop.Minimum_Loop_Temperature = 1.0
    chillLoop.Maximum_Loop_Flow_Rate = 'autosize'
    chillLoop.Minimum_Loop_Flow_Rate = 0
    chillLoop.Plant_Loop_Volume = 'autosize'
    chillLoop.Load_Distribution_Scheme = 'Optimal'
    #  PlantEquipmentOperationSchemes
    pltEqOpSchemes = idfVar.newidfobject("PlantEquipmentOperationSchemes".upper(), 'CoolSys1 Loop Operation Scheme List')
    chillLoop.Plant_Equipment_Operation_Scheme_Name = pltEqOpSchemes.Name
    pltEqOpSchemes.Control_Scheme_1_Object_Type = 'PlantEquipmentOperation:CoolingLoad'
    pltEqOpSchemes.Control_Scheme_1_Schedule_Name = "qqAlways_1"
    #  PlantEquipmentOperation:CoolingLoad
    pltEqOpClLd = idfVar.newidfobject("PlantEquipmentOperation:CoolingLoad".upper(), 'CoolSys1 Operation Scheme')
    pltEqOpSchemes.Control_Scheme_1_Name = pltEqOpClLd.Name
    pltEqOpClLd.Load_Range_1_Lower_Limit = 0.0
    pltEqOpClLd.Load_Range_1_Upper_Limit = 1000000000000000
    #PlantEquipmentList
    pltEqLstChlr = idfVar.newidfobject("PlantEquipmentList".upper(), 'CoolSys1 Equipment List')
    pltEqOpClLd.Range_1_Equipment_List_Name = pltEqLstChlr.Name
    pltEqLstChlr.Equipment_1_Object_Type = 'Chiller:Electric:EIR'
    #  OutdoorAir:Node
    outdoorairnode = idfVar.newidfobject("OutdoorAir:Node".upper(), 'CoolSys1 Chillercondenser OA inlet')
    #  Chiller:Electric:EIR
    chlrEIR = idfVar.newidfobject("Chiller:Electric:EIR".upper(), 'CoolSys1 Chiller')
    pltEqLstChlr.Equipment_1_Name = chlrEIR.Name
    chlrEIR.Reference_Capacity = 'autosize'
    chlrEIR.Reference_COP = 3.53 #changed to be consistent wuith HCE15 - was 3
    chlrEIR.Reference_Leaving_Chilled_Water_Temperature = 6.67
    chlrEIR.Reference_Entering_Condenser_Fluid_Temperature = 29.4
    chlrEIR.Reference_Chilled_Water_Flow_Rate = 'autosize'
    chlrEIR.Reference_Condenser_Fluid_Flow_Rate = 'autosize'
    chlrEIR.Minimum_Part_Load_Ratio = 0.1
#    chlrEIR.Minimum_Part_Load_Ratio = 0.0
    chlrEIR.Maximum_Part_Load_Ratio = 1.0
    chlrEIR.Optimum_Part_Load_Ratio = 1.0
    chlrEIR.Minimum_Unloading_Ratio = 0.1
    chlrEIR.Chilled_Water_Inlet_Node_Name = 'CoolSys1 Pump-CoolSys1 ChillerNode'
    chlrEIR.Chilled_Water_Outlet_Node_Name = 'CoolSys1 Supply Equipment Outlet Node'
    chlrEIR.Condenser_Inlet_Node_Name = outdoorairnode.Name
    chlrEIR.Condenser_Outlet_Node_Name = 'CoolSys1 Chillercondenser outlet'
    chlrEIR.Condenser_Type = 'AirCooled'
    chlrEIR.Condenser_Fan_Power_Ratio = ''
    chlrEIR.Fraction_of_Compressor_Electric_Consumption_Rejected_by_Condenser = ''
    chlrEIR.Leaving_Chilled_Water_Lower_Temperature_Limit = 5.0
    chlrEIR.Chiller_Flow_Mode = 'ConstantFlow'
    chlrEIR.Design_Heat_Recovery_Water_Flow_Rate = 0.0
    #  Curve:Biquadratic (chiller capacity function temperature)
    chlrCapFt = idfVar.newidfobject("Curve:Biquadratic".upper(), 'qqChillerCentCapFT')
    chlrEIR.Cooling_Capacity_Function_of_Temperature_Curve_Name = chlrCapFt.Name
    chlrCapFt.Coefficient1_Constant = 1.0215
    chlrCapFt.Coefficient2_x = 0.0370
    chlrCapFt.Coefficient3_x2 = 0.0002
    chlrCapFt.Coefficient4_y = -0.0039
    chlrCapFt.Coefficient5_y2 = -0.0001
    chlrCapFt.Coefficient6_xy = -0.0003
    chlrCapFt.Minimum_Value_of_x = 5.0
    chlrCapFt.Maximum_Value_of_x = 10.0
    chlrCapFt.Minimum_Value_of_y = 24.0
    chlrCapFt.Maximum_Value_of_y = 35.0
    #  Curve:Biquadratic (chiller efficiency function temperature)
    chlrEirFt = idfVar.newidfobject("Curve:Biquadratic".upper(), 'qqChillerCentEIRFT')
    chlrEIR.Electric_Input_to_Cooling_Output_Ratio_Function_of_Temperature_Curve_Name = chlrEirFt.Name
    chlrEirFt.Coefficient1_Constant = 0.8748
    chlrEirFt.Coefficient2_x = -0.0045
    chlrEirFt.Coefficient3_x2 = 0.0005
    chlrEirFt.Coefficient4_y = -0.0055
    chlrEirFt.Coefficient5_y2 = 0.0005
    chlrEirFt.Coefficient6_xy = -0.0007
    chlrEirFt.Minimum_Value_of_x = 5.0
    chlrEirFt.Maximum_Value_of_x = 10.0
    chlrEirFt.Minimum_Value_of_y = 24.0
    chlrEirFt.Maximum_Value_of_y = 35.0
    #  Curve:Quadratic (chiller efficiency function of part load
    curveEirPlr = idfVar.newidfobject("Curve:Quadratic".upper(), 'qqChillerCentEIRPLR')
    chlrEIR.Electric_Input_to_Cooling_Output_Ratio_Function_of_Part_Load_Ratio_Curve_Name = curveEirPlr.Name
    curveEirPlr.Coefficient1_Constant = 0.0705 #changed to be consistent with HCE15 - was 0.0637
    curveEirPlr.Coefficient2_x = 0.4277 #changed to be consistent with HCE15 - was 0.5849
    curveEirPlr.Coefficient3_x2 = 0.5008 #changed to be consistent with HCE15 - was 0.3528
    curveEirPlr.Minimum_Value_of_x = 0
    curveEirPlr.Maximum_Value_of_x = 1.0
    #put chiller on the supply branch
    listForNewBranch = [chlrEIR,]
    supEqBranch = idfVar.getobject('BRANCH', 'CoolSys1 Supply Equipment Branch 1')
    newSupEqBranch = hvacbuilder.replacebranch(idfVar, chillLoop, supEqBranch, listForNewBranch, fluid='Water')
    supPipe = idfVar.getobject('PIPE:ADIABATIC','CoolSys1 Supply Equipment Branch 1_pipe')
    idfVar.removeidfobject(supPipe)

    #  SetpointManager:Scheduled
    setPtManSchedChW = idfVar.newidfobject("SetpointManager:Scheduled".upper(), 'CoolSys1 Loop Setpoint Manager')
    setPtManSchedChW.Control_Variable = 'Temperature'
    setPtManSchedChW.Setpoint_Node_or_NodeList_Name = 'CoolSys1 Supply Outlet'
    #  Schedule:Compact
    chwTempSchd = idfVar.newidfobject("Schedule:Compact".upper(),'qqCW-Loop-Temp-Schedule')
    setPtManSchedChW.Schedule_Name = chwTempSchd.Name
    chwTempSchd.Schedule_Type_Limits_Name = "Temperature"
    chwTempSchd.Field_1 = "Through: 12/31"
    chwTempSchd.Field_2 = "For: AllDays"
    chwTempSchd.Field_3 = "Until: 24:00"
    chwTempSchd.Field_4 = "15.0"
    #  Pump:VariableSpeed
    pmpVarSpd = idfVar.newidfobject("Pump:VariableSpeed".upper(),'CoolSys1 Pump')
    pmpVarSpd.Inlet_Node_Name = 'CoolSys1 Supply Inlet Node'
    pmpVarSpd.Outlet_Node_Name = 'CoolSys1 Pump-CoolSys1 ChillerNodeviaConnector'
    pmpVarSpd.Rated_Flow_Rate = 'autosize'
    pmpVarSpd.Rated_Pump_Head = 120000
    pmpVarSpd.Rated_Power_Consumption = 'autosize'
    pmpVarSpd.Motor_Efficiency = 0.9
    pmpVarSpd.Fraction_of_Motor_Inefficiencies_to_Fluid_Stream = 0.0
    pmpVarSpd.Coefficient_1_of_the_Part_Load_Performance_Curve = 0
    pmpVarSpd.Coefficient_2_of_the_Part_Load_Performance_Curve = 1
    pmpVarSpd.Coefficient_3_of_the_Part_Load_Performance_Curve = 0
    pmpVarSpd.Coefficient_4_of_the_Part_Load_Performance_Curve = 0
    pmpVarSpd.Minimum_Flow_Rate = 0.0
    pmpVarSpd.Pump_Control_Type = 'Intermittent'
    #put pump on the supply inlet branch
    listForNewBranch = [pmpVarSpd,]
    supInBranch = idfVar.getobject('BRANCH', 'CoolSys1 Supply Inlet Branch')
    newSupInBranch = hvacbuilder.replacebranch(idfVar, chillLoop, supInBranch, listForNewBranch, fluid='Water')
    supPipe = idfVar.getobject('PIPE:ADIABATIC','CoolSys1 Supply Inlet Branch_pipe')
    idfVar.removeidfobject(supPipe)
    #construct demand side of loop
    if calledFrom == 'HS59_ChlBeam':
        alSdHvCooledBeams = idfVar.idfobjects['AirTerminal:SingleDuct:ConstantVolume:CooledBeam'.upper()]
        for alSdHvCooledBeam in alSdHvCooledBeams:
            oldBranch = idfVar.getobject('BRANCH','CoolSys1 ' + alSdHvCooledBeam.Name)
            newList = [alSdHvCooledBeam,]
            newCoilBranch = hvacbuilder.replacebranch(idfVar, chillLoop, oldBranch, newList, fluid='Water')
            #the previous line puts the hot water nodes on the brach instead of the chilled water nodes
            #begin workaround
            newCoilBranch.Component_1_Inlet_Node_Name = alSdHvCooledBeam.Chilled_Water_Inlet_Node_Name
            newCoilBranch.Component_1_Outlet_Node_Name = alSdHvCooledBeam.Chilled_Water_Outlet_Node_Name
            #end workaround
            demPipe = idfVar.getobject('PIPE:ADIABATIC','CoolSys1 ' + alSdHvCooledBeam.Name + '_pipe')
            idfVar.removeidfobject(demPipe)
    else:
        znLtRadVaris = idfVar.idfobjects['ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper()]
        for znLtRadVari in znLtRadVaris:
            #print znLtRadVari.Zone_Name
            oldBranch = idfVar.getobject('BRANCH','CoolSys1 ' + znLtRadVari.Name)
            newList = [znLtRadVari,]
            newCoilBranch = hvacbuilder.replacebranch(idfVar, chillLoop, oldBranch, newList, fluid='Water')
            #the previous line puts the hot water nodes on the brach instead of the chilled water nodes
            #begin workaround
            newCoilBranch.Component_1_Inlet_Node_Name = znLtRadVari.Cooling_Water_Inlet_Node_Name
            newCoilBranch.Component_1_Outlet_Node_Name = znLtRadVari.Cooling_Water_Outlet_Node_Name
            #end workaround
            demPipe = idfVar.getobject('PIPE:ADIABATIC','CoolSys1 ' + znLtRadVari.Name + '_pipe')
            idfVar.removeidfobject(demPipe)
    # Sizing:Plant
    sizPlantCool = idfVar.newidfobject("Sizing:Plant".upper())
    sizPlantCool.Plant_or_Condenser_Loop_Name = 'CoolSys1'
    sizPlantCool.Loop_Type = 'Cooling'
    sizPlantCool.Design_Loop_Exit_Temperature = 15.0
    sizPlantCool.Loop_Design_Temperature_Difference = 5.6 #was 3

def fixZeroBranches(idfVar):
    brnchs = idfVar.idfobjects['Branch'.upper()]
    for brnch in brnchs:
        if brnch.Maximum_Flow_Rate == '0':
            brnch.Maximum_Flow_Rate =''

def fixRefrigRackAirInletNode(idfVar):
    racks = idfVar.idfobjects['Refrigeration:CompressorRack'.upper()]
    for rack in racks:
        idfVar.newidfobject("OutdoorAir:Node".upper(), rack.Condenser_Air_Inlet_Node_Name)

def measHV02_DOASrec(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HV02','')
    adjustTransformerCapacity(theIdf,oldFileName)
    deleteEMSforHVAC(theIdf)
    removeOAfromSizingSystem(theIdf)
    removeAirLoopOA(theIdf)
    addOutAirUnitPerZone(theIdf,bldgCode)
    #addExtraDiag(theIdf)
    fixHospitalZoneSplitter(theIdf)
    fixDanglingEvapCoolSetPtMan(theIdf)
    removeDanglingMAUexhaustBranch(theIdf)
    fixDanglingPTACreturn(theIdf)
    fixZoneSizingSupplyTempForDOASrec(theIdf)
    fixSensHeatRatio(theIdf,bldgCode,cityCode)
    fixStPtManSZrh(theIdf)
    #shortRunPeriod(theIdf,7)
    theIdf.saveas(newFileName)


def fixStPtManSZrh(idfVar):
    # fixes an issue with HV09 added SetpointManager:SingleZone:Reheat that is not needed in HV02
    # this combination does not happen often, ApartmentHighRise, Fairbanks
    nodeLists = idfVar.idfobjects["NodeList".upper()]
    nodeListNames = [nl.Name for nl in nodeLists]
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    airLoopBasedStPtNames = [al.Name + '_StPtMnSzRh' for al in airLoopHVACs]
    stPtMnSzRhs = idfVar.idfobjects["SetpointManager:SingleZone:Reheat".upper()]
    toDelete = []
    for stPtMnSzRh in stPtMnSzRhs:
        if stPtMnSzRh.Name in airLoopBasedStPtNames:
            if stPtMnSzRh.Zone_Inlet_Node_Name in nodeListNames:
                toDelete.append(stPtMnSzRh)
    for obj in toDelete:
        idfVar.removeidfobject(obj)

def fixSensHeatRatio(idfVar,bldgCode, cityCode):
    coilDX1s = idfVar.idfobjects['COIL:COOLING:DX:SINGLESPEED'.upper()]
    adjSHRs = {'HotelLarge-Memphis':0.59,              #orig 0.574
               'HotelLarge-Houston':0.60,              #orig 0.586
               'Hospital-Memphis':0.59,                #orig 0.578
               'Hospital-Miami':0.60,                  #orig 0.584
               'HotelLarge-Miami':0.60,                #orig 0.577
               'ApartmentHighRise-Houston':0.60,       #orig 0.585
               'ApartmentHighRise-Memphis':0.60,       #orig 0.581
               'OutPatientHealthCare-Memphis':0.59,    #orig 0.574
               'OutPatientHealthCare-Houston':0.60,    #orig 0.582
               'OutPatientHealthCare-Miami':0.59,      #orig 0.574
               'SchoolPrimary-Memphis':0.59,           #orig 0.573
               'SchoolPrimary-Houston':0.59,           #orig 0.581
               'SchoolPrimary-Miami':0.59,             #orig 0.572
               'RestaurantFastFood-Houston':0.60,      #orig 0.578
               'RestaurantFastFood-Memphis':0.59,      #orig 0.571
               'RestaurantFastFood-Miami':0.59,        #orig 0.571

    # probably also need fixing but not tested
               'SchoolSecondary-Memphis':0.59,
               'SchoolSecondary-Houston':0.59,
               'SchoolSecondary-Miami':0.59,
    }
    bldgCity = '{}-{}'.format(bldgCode,cityCode)
    if bldgCity in adjSHRs:
        for coilDX1 in coilDX1s:
            coilDX1.Gross_Rated_Sensible_Heat_Ratio = adjSHRs[bldgCity]


def fixZoneSizingSupplyTempForDOASrec(idfVar):
    #override the sizing zone to avoid an SHR error related to DX coils added to the zonal DOAS
    sizZones = idfVar.idfobjects['Sizing:Zone'.upper()]
    for sizZone in sizZones:
        sizZone.Zone_Cooling_Design_Supply_Air_Temperature = 12.8

def removeDanglingMAUexhaustBranch(idfVar):
     # should only happen in hotelsmall - the MAU has branch and fan that is not removed with the rest of removeAirLoopOA
    branchLists = idfVar.idfobjects["BranchList".upper()]
    for branchList in branchLists:
        if 'Exhaust' in branchList.Branch_2_Name:
            #print 'BRANCHLIST WITH SECOND NAME CONTAINING EXHAUST: ',branchList.Name, branchList.Branch_2_Name
            # this only occurs for hotelsmall
            curBranch = idfVar.getobject('Branch'.upper(),branchList.Branch_2_Name)
            component = idfVar.getobject(curBranch.Component_1_Object_Type.upper(),curBranch.Component_1_Name)
            idfVar.removeidfobject(curBranch)
            idfVar.removeidfobject(component)
            # now shorten the branchlist - the only way to do this is to make a copy without the last name and then delete the original
            newBranchList = idfVar.newidfobject('BranchList'.upper())
            newBranchList.Name = branchList.Name
            newBranchList.Branch_1_Name = branchList.Branch_1_Name
            idfVar.removeidfobject(branchList)

def fixDanglingPTACreturn(idfVar):
    # in the hotelsmall file, the ZoneHVAC:PackagedTerminalAirConditioner air inlet node was causing problem
    hxA2As = idfVar.idfobjects["HEATEXCHANGER:AIRTOAIR:SENSIBLEANDLATENT".upper()]
    hxA2ANdNms = [hx.Exhaust_Air_Inlet_Node_Name for hx in hxA2As]
    oaMxrs = idfVar.idfobjects["OutdoorAir:Mixer".upper()]
    oaMxrNdNms = [mxr.Return_Air_Stream_Node_Name for mxr in oaMxrs]
    nodeLists = idfVar.idfobjects["NodeList".upper()]
    zhPTACs = idfVar.idfobjects["ZoneHVAC:PackagedTerminalAirConditioner".upper()]
    for zhPTAC in zhPTACs:
        if zhPTAC.Air_Inlet_Node_Name in hxA2ANdNms and zhPTAC.Air_Inlet_Node_Name in oaMxrNdNms:
            # this only finds the hotelsmall as it should
            #print "OVERUSED NODE NAME: ", zhPTAC.Air_Inlet_Node_Name
            oldNodeName = zhPTAC.Air_Inlet_Node_Name
            newNodeName =  oldNodeName + '_q2'
            zhPTAC.Air_Inlet_Node_Name = newNodeName
            curOaMxr = idfVar.getobject('OutdoorAir:Mixer'.upper(),zhPTAC.Outdoor_Air_Mixer_Name)
            curOaMxr.Return_Air_Stream_Node_Name = newNodeName
            for nodeList in nodeLists:
                if nodeList.Node_1_Name == oldNodeName:
                    appendFieldValue(nodeList,newNodeName)

def fixDanglingEvapCoolSetPtMan(idfVar):
    # SETPOINTMANAGER:MIXEDAIR
    stPtMnMxs = idfVar.idfobjects["SETPOINTMANAGER:MIXEDAIR"]
    nameToDelete = []
    for stPtMnMx in stPtMnMxs:
        if stPtMnMx.Setpoint_Node_or_NodeList_Name:
            if 'IndEvapCool' in stPtMnMx.Name:
                nameToDelete.append(stPtMnMx.Name)
    for nm in nameToDelete:
        stPtMnMx = idfVar.getobject("SETPOINTMANAGER:MIXEDAIR",nm)
        idfVar.removeidfobject(stPtMnMx)
    # SetpointManager:OutdoorAirPretreat
    stPtMnOaps = idfVar.idfobjects["SetpointManager:OutdoorAirPretreat".upper()]
    nameToDelete = []
    for stPtMnOap in stPtMnOaps:
        if stPtMnOap.Setpoint_Node_or_NodeList_Name:
            if 'IndEvapCool' in stPtMnOap.Name:
                nameToDelete.append(stPtMnOap.Name)
    for nm in nameToDelete:
        stPtMnOap = idfVar.getobject("SetpointManager:OutdoorAirPretreat".upper(),nm)
        idfVar.removeidfobject(stPtMnOap)


def removeOAfromSizingSystem(idfVar):
    sizSyss = idfVar.idfobjects["Sizing:System".upper()]
    for sizSys in sizSyss:
        sizSys.Design_Outdoor_Air_Flow_Rate = 0
        sizSys.Central_Heating_Maximum_System_Air_Flow_Ratio = 0

def removeAirLoopOA(idfVar):
    # also sets up the zoneToHVACopSchName dictionary
    zoneToSys = associateZoneWithSys(idfVar)
    sysToToHVACopSchName = {}
    nodeLists = idfVar.idfobjects["NodeList".upper()]
    node1ToNodeList = {n.Node_1_Name:n for n in nodeLists}
    oaNodeLists = idfVar.idfobjects["OutdoorAir:NodeList".upper()]
    oaNodeListFromName = {n.Node_or_NodeList_Name_1:n for n in oaNodeLists}
    stPtMnMixAirs = idfVar.idfobjects["SetpointManager:MixedAir".upper()]
    stPtNdToStPtMnMixAir = {n.Setpoint_Node_or_NodeList_Name:n for n in stPtMnMixAirs}
    stPtMnOApres = idfVar.idfobjects["SetpointManager:OutdoorAirPretreat".upper()]
    stPtNdToStPtMnOApre = {n.Setpoint_Node_or_NodeList_Name.upper():n for n in stPtMnOApres}
    for zn in zoneToSys:
        curAirLpHvacNm = zoneToSys[zn]
        if curAirLpHvacNm in sysToToHVACopSchName:
            zoneToHVACopSchName[zn] = sysToToHVACopSchName[curAirLpHvacNm]
        else:
            curAirLpHvac = idfVar.getobject('AirLoopHVAC'.upper(),zoneToSys[zn])
            curBranchList = idfVar.getobject('BranchList'.upper(),curAirLpHvac.Branch_List_Name)
            curBranch = idfVar.getobject('Branch'.upper(),curBranchList.Branch_1_Name)
            #create a copy of the main branch since do not know how to get rid of trailing fields.
            newBranch = idfVar.newidfobject('Branch'.upper())
            newBranch.Name = curBranch.Name
            newBranch.Maximum_Flow_Rate = curBranch.Maximum_Flow_Rate
            newBranch.Pressure_Drop_Curve_Name = curBranch.Pressure_Drop_Curve_Name
            if curBranch.Component_1_Object_Type == 'AirLoopHVAC:OutdoorAirSystem':
                oldAirLpOAsysNm = curBranch.Component_1_Name
                oldAirLpOAsysInNdNm = curBranch.Component_1_Inlet_Node_Name
                oldAirLpOAsysOutNdNm = curBranch.Component_1_Outlet_Node_Name
                old2ndCompInNdNm = curBranch.Component_2_Inlet_Node_Name
                old2ndCompOutNdNm = curBranch.Component_2_Outlet_Node_Name
                # remove the AirLoopHVAC:OutdoorAirSystem
                #first of up to five components on main branch
                newBranch.Component_1_Object_Type = curBranch.Component_2_Object_Type
                newBranch.Component_1_Name = curBranch.Component_2_Name
                #keep track of the first component to fix later
                brknInletNdCompType = curBranch.Component_2_Object_Type
                brknInletNdCompNm = curBranch.Component_2_Name
                newBranch.Component_1_Inlet_Node_Name =  curBranch.Component_1_Inlet_Node_Name #leave first inlet node unchanged
                newBranch.Component_1_Outlet_Node_Name = curBranch.Component_2_Outlet_Node_Name
                newBranch.Component_1_Branch_Control_Type = curBranch.Component_2_Branch_Control_Type
                if curBranch.Component_3_Name:
                    newBranch.Component_2_Object_Type = curBranch.Component_3_Object_Type
                    newBranch.Component_2_Name = curBranch.Component_3_Name
                    newBranch.Component_2_Inlet_Node_Name = curBranch.Component_3_Inlet_Node_Name
                    newBranch.Component_2_Outlet_Node_Name = curBranch.Component_3_Outlet_Node_Name
                    newBranch.Component_2_Branch_Control_Type = curBranch.Component_3_Branch_Control_Type
                if curBranch.Component_4_Name:
                    newBranch.Component_3_Object_Type = curBranch.Component_4_Object_Type
                    newBranch.Component_3_Name = curBranch.Component_4_Name
                    newBranch.Component_3_Inlet_Node_Name = curBranch.Component_4_Inlet_Node_Name
                    newBranch.Component_3_Outlet_Node_Name = curBranch.Component_4_Outlet_Node_Name
                    newBranch.Component_3_Branch_Control_Type = curBranch.Component_4_Branch_Control_Type
                if curBranch.Component_5_Name:
                    newBranch.Component_4_Object_Type = curBranch.Component_5_Object_Type
                    newBranch.Component_4_Name = curBranch.Component_5_Name
                    newBranch.Component_4_Inlet_Node_Name = curBranch.Component_5_Inlet_Node_Name
                    newBranch.Component_4_Outlet_Node_Name = curBranch.Component_5_Outlet_Node_Name
                    newBranch.Component_4_Branch_Control_Type = curBranch.Component_5_Branch_Control_Type
                if curBranch.Component_6_Name:
                    newBranch.Component_5_Object_Type = curBranch.Component_6_Object_Type
                    newBranch.Component_5_Name = curBranch.Component_6_Name
                    newBranch.Component_5_Inlet_Node_Name = curBranch.Component_6_Inlet_Node_Name
                    newBranch.Component_5_Outlet_Node_Name = curBranch.Component_6_Outlet_Node_Name
                    newBranch.Component_5_Branch_Control_Type = curBranch.Component_6_Branch_Control_Type
                if curBranch.Component_7_Name:
                    newBranch.Component_6_Object_Type = curBranch.Component_7_Object_Type
                    newBranch.Component_6_Name = curBranch.Component_7_Name
                    newBranch.Component_6_Inlet_Node_Name = curBranch.Component_7_Inlet_Node_Name
                    newBranch.Component_6_Outlet_Node_Name = curBranch.Component_7_Outlet_Node_Name
                    newBranch.Component_6_Branch_Control_Type = curBranch.Component_7_Branch_Control_Type
                if curBranch.Component_8_Name:
                    newBranch.Component_7_Object_Type = curBranch.Component_8_Object_Type
                    newBranch.Component_7_Name = curBranch.Component_8_Name
                    newBranch.Component_7_Inlet_Node_Name = curBranch.Component_8_Inlet_Node_Name
                    newBranch.Component_7_Outlet_Node_Name = curBranch.Component_8_Outlet_Node_Name
                    newBranch.Component_7_Branch_Control_Type = curBranch.Component_8_Branch_Control_Type
                # now remove the original main branch
                idfVar.removeidfobject(curBranch)
                #identify the fan in the branch
                curFanType = ''
                curFanNm = ''
                if 'fan' in newBranch.Component_1_Object_Type.lower():
                    curFanType = newBranch.Component_1_Object_Type
                    curFanNm = newBranch.Component_1_Name
                elif 'fan' in newBranch.Component_2_Object_Type.lower():
                    curFanType = newBranch.Component_2_Object_Type
                    curFanNm = newBranch.Component_2_Name
                elif 'fan' in newBranch.Component_3_Object_Type.lower():
                    curFanType = newBranch.Component_3_Object_Type
                    curFanNm = newBranch.Component_3_Name
                elif 'fan' in newBranch.Component_4_Object_Type.lower():
                    curFanType = newBranch.Component_4_Object_Type
                    curFanNm = newBranch.Component_4_Name
                elif 'fan' in newBranch.Component_5_Object_Type.lower():
                    curFanType = newBranch.Component_5_Object_Type
                    curFanNm = newBranch.Component_5_Name
                elif 'fan' in newBranch.Component_6_Object_Type.lower():
                    curFanType = newBranch.Component_6_Object_Type
                    curFanNm = newBranch.Component_6_Name
                elif 'fan' in newBranch.Component_7_Object_Type.lower():
                    curFanType = newBranch.Component_7_Object_Type
                    curFanNm = newBranch.Component_7_Name
                elif 'fan' in newBranch.Component_8_Object_Type.lower():
                    curFanType = newBranch.Component_8_Object_Type
                    curFanNm = newBranch.Component_8_Name
                elif 'AirLoopHVAC:UnitaryHeatPump:WaterToAir' == newBranch.Component_1_Object_Type:
                    curHvacObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper(),newBranch.Component_1_Name)
                    curHvacObj.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                    curFanType = curHvacObj.Supply_Air_Fan_Object_Type
                    curFanNm = curHvacObj.Supply_Air_Fan_Name
                elif 'AirLoopHVAC:Unitary:Furnace:HeatCool' == newBranch.Component_1_Object_Type:
                    curHvacObj = idfVar.getobject('AirLoopHVAC:Unitary:Furnace:HeatCool'.upper(),newBranch.Component_1_Name)
                    curHvacObj.Furnace_Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                    curFanType = curHvacObj.Supply_Fan_Object_Type
                    curFanNm = curHvacObj.Supply_Fan_Name
                elif 'AirLoopHVAC:UnitaryHeatPump:AirToAir' == newBranch.Component_1_Object_Type:
                    curHvacObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper(),newBranch.Component_1_Name)
                    curHvacObj.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                    curFanType = curHvacObj.Supply_Air_Fan_Object_Type
                    curFanNm = curHvacObj.Supply_Air_Fan_Name
                elif 'AirLoopHVAC:UnitaryHeatCool' == newBranch.Component_1_Object_Type:
                    curHvacObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatCool'.upper(),newBranch.Component_1_Name)
                    curHvacObj.Unitary_System_Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                    curFanType = curHvacObj.Supply_Fan_Object_Type
                    curFanNm = curHvacObj.Supply_Fan_Name
                elif 'AirLoopHVAC:UnitarySystem' == newBranch.Component_1_Object_Type:
                    curHvacObj = idfVar.getobject('AirLoopHVAC:UnitarySystem'.upper(),newBranch.Component_1_Name)
                    curHvacObj.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                    curFanType = curHvacObj.Supply_Fan_Object_Type
                    curFanNm = curHvacObj.Supply_Fan_Name
                if curFanNm:
                    curFan = idfVar.getobject(curFanType.upper(),curFanNm)
                    fanAvailNm = curFan.Availability_Schedule_Name
                    sysToToHVACopSchName[curAirLpHvacNm] = fanAvailNm
                    zoneToHVACopSchName[zn] = fanAvailNm
                    if curFan.Air_Inlet_Node_Name == old2ndCompInNdNm:
                        curFan.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                else:
                    print "Fan object not located in AirLoopHVAC: ", curAirLpHvacNm
                    print newBranch
                # fix the inlet node on other objects that now appear first
                brknInletNdObj = idfVar.getobject(brknInletNdCompType.upper(),brknInletNdCompNm)
                if brknInletNdCompType == 'Humidifier:Steam:Electric':
                    brknInletNdObj.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                elif brknInletNdCompType == 'Coil:Cooling:Water':
                    brknInletNdObj.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                elif brknInletNdCompType == 'CoilSystem:Cooling:DX':
                    brknInletNdObj.DX_Cooling_Coil_System_Inlet_Node_Name = oldAirLpOAsysInNdNm
                    brknCoilObj = idfVar.getobject(brknInletNdObj.Cooling_Coil_Object_Type.upper(),brknInletNdObj.Cooling_Coil_Name)
                    brknCoilObj.Air_Inlet_Node_Name = oldAirLpOAsysInNdNm
                # now remove the pieces of the old OA system
                oldAirLpOAsys = idfVar.getobject('AirLoopHVAC:OutdoorAirSystem'.upper(),oldAirLpOAsysNm)
                oldAirLpCntlList = idfVar.getobject('AirLoopHVAC:ControllerList'.upper(),oldAirLpOAsys.Controller_List_Name)
                oldCntrlOA = idfVar.getobject('Controller:OutdoorAir'.upper(),oldAirLpCntlList.Controller_1_Name)
                if oldCntrlOA.Actuator_Node_Name in node1ToNodeList:
                    oldNodeList = node1ToNodeList[oldCntrlOA.Actuator_Node_Name]
                    # THIS GENERATES AN ERROR: oldOaNodeList = idfVar.getobject('OutdoorAir:NodeList'.upper(),oldNodeList.Name)
                    oldOaNodeList = oaNodeListFromName[oldNodeList.Name]
                    idfVar.removeidfobject(oldNodeList)
                    idfVar.removeidfobject(oldOaNodeList)
                if oldCntrlOA.Mixed_Air_Node_Name in stPtNdToStPtMnMixAir:
                    oldStPtMnMixAir = stPtNdToStPtMnMixAir[oldCntrlOA.Mixed_Air_Node_Name]
                    idfVar.removeidfobject(oldStPtMnMixAir)
                idfVar.removeidfobject(oldCntrlOA)
                idfVar.removeidfobject(oldAirLpCntlList)
                oldAirLpOAsysEqList = idfVar.getobject('AirLoopHVAC:OutdoorAirSystem:EquipmentList'.upper(),oldAirLpOAsys.Outdoor_Air_Equipment_List_Name)
                if 'OutdoorAir:Mixer' == oldAirLpOAsysEqList.Component_1_Object_Type:
                    oldOAmix = idfVar.getobject('OutdoorAir:Mixer'.upper(),oldAirLpOAsysEqList.Component_1_Name)
                    idfVar.removeidfobject(oldOAmix)
                elif 'OutdoorAir:Mixer' == oldAirLpOAsysEqList.Component_2_Object_Type:
                    oldOAmix = idfVar.getobject('OutdoorAir:Mixer'.upper(),oldAirLpOAsysEqList.Component_2_Name)
                    idfVar.removeidfobject(oldOAmix)
                elif 'OutdoorAir:Mixer' == oldAirLpOAsysEqList.Component_3_Object_Type:
                    oldOAmix = idfVar.getobject('OutdoorAir:Mixer'.upper(),oldAirLpOAsysEqList.Component_3_Name)
                    idfVar.removeidfobject(oldOAmix)
                elif 'OutdoorAir:Mixer' == oldAirLpOAsysEqList.Component_4_Object_Type:
                    oldOAmix = idfVar.getobject('OutdoorAir:Mixer'.upper(),oldAirLpOAsysEqList.Component_4_Name)
                    idfVar.removeidfobject(oldOAmix)
                hxFound = False
                if 'HeatExchanger:AirToAir:SensibleAndLatent' == oldAirLpOAsysEqList.Component_1_Object_Type:
                    oldHX = idfVar.getobject('HeatExchanger:AirToAir:SensibleAndLatent'.upper(),oldAirLpOAsysEqList.Component_1_Name)
                    hxFound = True
                elif 'HeatExchanger:AirToAir:SensibleAndLatent' == oldAirLpOAsysEqList.Component_2_Object_Type:
                    oldHX = idfVar.getobject('HeatExchanger:AirToAir:SensibleAndLatent'.upper(),oldAirLpOAsysEqList.Component_2_Name)
                    hxFound = True
                elif 'HeatExchanger:AirToAir:SensibleAndLatent' == oldAirLpOAsysEqList.Component_3_Object_Type:
                    oldHX = idfVar.getobject('HeatExchanger:AirToAir:SensibleAndLatent'.upper(),oldAirLpOAsysEqList.Component_3_Name)
                    hxFound = True
                if hxFound:
                    if oldHX.Supply_Air_Outlet_Node_Name.upper() in stPtNdToStPtMnOApre:
                        oldStPtMnOApre = stPtNdToStPtMnOApre[oldHX.Supply_Air_Outlet_Node_Name.upper()]
                        idfVar.removeidfobject(oldStPtMnOApre)
                    else:
                        print "oldStPtMnOApre not found: ", oldHX.Supply_Air_Outlet_Node_Name
                    idfVar.removeidfobject(oldHX)
                idfVar.removeidfobject(oldAirLpOAsysEqList)
                idfVar.removeidfobject(oldAirLpOAsys)
                # fix odd SetpointManager:MixedAir in retail stand alone that references a node that was deleted
                for stPtMnMixAir in stPtMnMixAirs:
                    if stPtMnMixAir.Fan_Inlet_Node_Name == old2ndCompInNdNm:
                        stPtMnMixAir.Fan_Inlet_Node_Name = newBranch.Component_1_Inlet_Node_Name
                        if stPtMnMixAir.Fan_Outlet_Node_Name == old2ndCompInNdNm:
                            stPtMnMixAir.Fan_Outlet_Node_Name = newBranch.Component_1_Inlet_Node_Name
            else:
                print 'First component on main brach not an AirLoopHVAC:OutdoorAirSystem'

def addOutAirUnitPerZone(idfVar,bldgCode):
    zones = idfVar.idfobjects['Zone'.upper()]
    zoneNms = [zn.Name for zn in zones]
    zhvEqConns = idfVar.idfobjects['ZoneHVAC:EquipmentConnections'.upper()]
    zhvEqConnNms =[zn.Zone_Name for zn in zhvEqConns]
    noEqConnNms = [nm for nm in zoneNms if nm not in zhvEqConnNms]
#    print noEqConnNms # just to check which zones do not have a corresponding ZoneHVAC:EquipmentConnections
    nodeLists = idfVar.idfobjects['NodeList'.upper()]
    nodeListNms =[nd.Name for nd in nodeLists]
    znCtrlThStats = idfVar.idfobjects['ZoneControl:Thermostat'.upper()]
    statDualStPts = idfVar.idfobjects['ThermostatSetpoint:DualSetpoint'.upper()]
    if 'OR4_Flr_2' in zoneToHVACopSchName:
        del zoneToHVACopSchName['OR4_Flr_2']  #remove this zone from Hospital since it had unexplained errors
    if 'Laundry_Flr_1' in zoneToHVACopSchName:
        del zoneToHVACopSchName['Laundry_Flr_1']  #remove this zone from Hospital since it had unexplained errors
    for zhvEqConn in zhvEqConns:
        curExhVol =''
        curZnNm = zhvEqConn.Zone_Name
        if curZnNm in zoneToHVACopSchName:
            #retrieve the HVAC operating schedule
            curHvacOpSchNm = zoneToHVACopSchName[curZnNm]
            curZoneExhaustNodeName = ''
            curZoneExhaustNodeListName = zhvEqConn.Zone_Air_Exhaust_Node_or_NodeList_Name
            if curZoneExhaustNodeListName:
                if curZoneExhaustNodeListName in nodeListNms:
                    curZoneExhaustNodeListObj = idfVar.getobject('NodeList'.upper(),curZoneExhaustNodeListName)
                    curZoneExhaustNodeName = curZoneExhaustNodeListObj.Node_1_Name
                    # print curZnNm, curZoneExhaustNodeName
                else:
                    # assume the node name is used directly
                    curZoneExhaustNodeName = curZoneExhaustNodeListName
                    # note that unit heaters in HotelSmall use exhaust node as input to unit heater
                    #print curZnNm, curZoneExhaustNodeListName
                    #print "curZoneExhaustNodeName: ", curZoneExhaustNodeName
            else:
                # create nodelist
                curNodeList = idfVar.newidfobject("NodeList".upper())
                curZoneExhaustNodeListName = curZnNm + '_ExhaustNodeList'
                curNodeList.Name = curZoneExhaustNodeListName
                curZoneExhaustNodeName = curZnNm + '_ExhaustNode'
                curNodeList.Node_1_Name =curZoneExhaustNodeName
                # attach nodelist
                zhvEqConn.Zone_Air_Exhaust_Node_or_NodeList_Name = curZoneExhaustNodeName
            # almost all ZoneHVAC:EquipmentList are just a single zone equipment but some buildings have two. None have three.
            eqLstName = zhvEqConn.Zone_Conditioning_Equipment_List_Name
            curZhvEqList = idfVar.getobject('ZoneHVAC:EquipmentList'.upper(),eqLstName)
            # fix for hotellarge to skip zones that use ZoneHVAC:FourPipeFanCoil because of OutdoorAir:Mixer that is present at zone level
            if curZhvEqList.Zone_Equipment_2_Object_Type == 'ZoneHVAC:FourPipeFanCoil':
                continue
            # print curZhvEqList
            if curZhvEqList.Zone_Equipment_1_Object_Type != 'Fan:ZoneExhaust':
                if curZhvEqList.Zone_Equipment_2_Object_Type:
                    #if the second item is Fan:ZoneExhaust don't copy it
                    if curZhvEqList.Zone_Equipment_2_Object_Type != 'Fan:ZoneExhaust':
                        curZhvEqList.Zone_Equipment_3_Object_Type = curZhvEqList.Zone_Equipment_2_Object_Type
                        curZhvEqList.Zone_Equipment_3_Name = curZhvEqList.Zone_Equipment_2_Name
                        curZhvEqList.Zone_Equipment_3_Cooling_Sequence = 3
                        curZhvEqList.Zone_Equipment_3_Heating_or_NoLoad_Sequence = 3
                    else: #now remove the Fan:ZoneExhaust
                        oldFanZoneExhaust = idfVar.getobject('Fan:ZoneExhaust'.upper(),curZhvEqList.Zone_Equipment_2_Name)
                        curExhVol = oldFanZoneExhaust.Maximum_Flow_Rate
                        idfVar.removeidfobject(oldFanZoneExhaust)
                curZhvEqList.Zone_Equipment_2_Object_Type = curZhvEqList.Zone_Equipment_1_Object_Type
                curZhvEqList.Zone_Equipment_2_Name = curZhvEqList.Zone_Equipment_1_Name
                curZhvEqList.Zone_Equipment_2_Cooling_Sequence = 2
                curZhvEqList.Zone_Equipment_2_Heating_or_NoLoad_Sequence = 2
                curZhvEqList.Zone_Equipment_1_Object_Type = 'ZoneHVAC:OutdoorAirUnit'
                curZhvEqList.Zone_Equipment_1_Name = curZnNm + '_OutAirUnit'
                curZhvEqList.Zone_Equipment_1_Cooling_Sequence = 1
                curZhvEqList.Zone_Equipment_1_Heating_or_NoLoad_Sequence = 1
            else:
                # if the first item is a Fan:ZoneExhaust just substitue the OA unit
                # now remove the Fan:ZoneExhaust but save the flow rate
                oldFanZoneExhaust = idfVar.getobject('Fan:ZoneExhaust'.upper(),curZhvEqList.Zone_Equipment_1_Name)
                curExhVol = oldFanZoneExhaust.Maximum_Flow_Rate
                idfVar.removeidfobject(oldFanZoneExhaust)
                curZhvEqList.Zone_Equipment_1_Object_Type = 'ZoneHVAC:OutdoorAirUnit'
                curZhvEqList.Zone_Equipment_1_Name = curZnNm + '_OutAirUnit'
                curZhvEqList.Zone_Equipment_1_Cooling_Sequence = 1
                curZhvEqList.Zone_Equipment_1_Heating_or_NoLoad_Sequence = 1
            # find the heating and cooling thermostat schedules
            origHeatNm = ''
            origCoolNm = ''
            for znCtrlThStat in znCtrlThStats:
                if curZnNm == znCtrlThStat.Zone_or_ZoneList_Name:
                    if znCtrlThStat.Control_1_Object_Type == 'ThermostatSetpoint:DualSetpoint':
                        curStatDualStPtNm = znCtrlThStat.Control_1_Name
                    elif znCtrlThStat.Control_2_Object_Type == 'ThermostatSetpoint:DualSetpoint':
                        curStatDualStPtNm = znCtrlThStat.Control_2_Name
                    elif znCtrlThStat.Control_3_Object_Type == 'ThermostatSetpoint:DualSetpoint':
                        curStatDualStPtNm = znCtrlThStat.Control_3_Name
                    if curStatDualStPtNm:
                        curStatDualStPt = idfVar.getobject('ThermostatSetpoint:DualSetpoint'.upper(),curStatDualStPtNm)
                        origHeatNm =  curStatDualStPt.Heating_Setpoint_Temperature_Schedule_Name
                        origCoolNm = curStatDualStPt.Cooling_Setpoint_Temperature_Schedule_Name
            if not origCoolNm :
                print "Did not find cooling thermostat schedule in zone:", curZnNm
            # create ZoneHVAC:OutdoorAirUnit
            curZnHvOaUnit = idfVar.newidfobject("ZoneHVAC:OutdoorAirUnit".upper())
            curZnHvOaUnit.Name = curZnNm + '_OutAirUnit'
            curZnHvOaUnit.Availability_Schedule_Name = curHvacOpSchNm
            curZnHvOaUnit.Zone_Name = curZnNm
            curZnHvOaUnit.Outdoor_Air_Flow_Rate = 'autosize'
            curZnHvOaUnit.Outdoor_Air_Schedule_Name = curHvacOpSchNm
            curZnHvOaUnit.Supply_Fan_Name = curZnNm + '_OA_Fan'
            curZnHvOaUnit.Supply_Fan_Placement = 'DrawThrough'
            curZnHvOaUnit.Exhaust_Fan_Name = curZnNm + '_Exh_Fan'
            curZnHvOaUnit.Exhaust_Air_Flow_Rate = 'autosize'
            curZnHvOaUnit.Exhaust_Air_Schedule_Name = curHvacOpSchNm
            curZnHvOaUnit.Unit_Control_Type = 'TemperatureControl'
            curZnHvOaUnit.High_Air_Control_Temperature_Schedule_Name = origCoolNm
            curZnHvOaUnit.Low_Air_Control_Temperature_Schedule_Name = origHeatNm
            curZnHvOaUnit.Outdoor_Air_Node_Name = curZnNm + '_OutAirNd'
            curZnHvOaUnit.AirOutlet_Node_Name = curZnNm + '_ZnInletNd'
            curZnHvOaUnit.AirInlet_Node_Name = curZoneExhaustNodeName # was curZnNm + '_ZnOutletNd'
            curZnHvOaUnit.Supply_FanOutlet_Node_Name = curZnNm + '_FanOutletNd'
            curZnHvOaUnit.Outdoor_Air_Unit_List_Name = curZnNm + '_OutAirUnitEqList'
            # ZoneHVAC:OutdoorAirUnit:EquipmentList
            curOaUnitEqLst = idfVar.newidfobject("ZoneHVAC:OutdoorAirUnit:EquipmentList".upper())
            curOaUnitEqLst.Name =  curZnNm + '_OutAirUnitEqList'
            curOaUnitEqLst.Component_1_Object_Type = 'HeatExchanger:AirToAir:SensibleAndLatent'
            curOaUnitEqLst.Component_1_Name = curZnNm + '_HX'
            curOaUnitEqLst.Component_2_Object_Type = 'CoilSystem:Cooling:DX'
            curOaUnitEqLst.Component_2_Name = curZnNm + '_DXsys'
            curOaUnitEqLst.Component_3_Object_Type = 'Coil:Heating:Gas'
            curOaUnitEqLst.Component_3_Name = curZnNm + '_GasHt'

            # Fan:ConstantVolume (ouside air fan)
            curFanOA = idfVar.newidfobject("Fan:ConstantVolume".upper())
            curFanOA.Name = curZnNm + '_OA_Fan'
            curFanOA.Availability_Schedule_Name = curHvacOpSchNm
            curFanOA.Fan_Total_Efficiency = 0.8
            curFanOA.Pressure_Rise = 125
            curFanOA.Maximum_Flow_Rate = 'autosize'
            curFanOA.Motor_Efficiency = 0.9
            curFanOA.Motor_In_Airstream_Fraction = 1.0
            curFanOA.Air_Inlet_Node_Name = curZnNm + '_FurnOutNd'
            curFanOA.Air_Outlet_Node_Name = curZnNm + '_ZnInletNd'

#            # Fan:VariableVolume (ouside air fan)
#            curFanOA = idfVar.newidfobject("Fan:VariableVolume".upper())
#            curFanOA.Name = curZnNm + '_OA_Fan'
#            curFanOA.Availability_Schedule_Name = curHvacOpSchNm
#            curFanOA.Fan_Total_Efficiency = 0.8
#            curFanOA.Pressure_Rise = 125 # half inch
#            curFanOA.Maximum_Flow_Rate = 'autosize'
#            curFanOA.Fan_Power_Minimum_Flow_Rate_Input_Method = 'Fraction'
#            curFanOA.Fan_Power_Minimum_Flow_Fraction = 0.25
#            curFanOA.Fan_Power_Minimum_Air_Flow_Rate = ''
#            curFanOA.Motor_Efficiency = 0.9
#            curFanOA.Motor_In_Airstream_Fraction = 1.0
#            curFanOA.Fan_Power_Coefficient_1 = 0.040759894
#            curFanOA.Fan_Power_Coefficient_2 = 0.08804497
#            curFanOA.Fan_Power_Coefficient_3 = -0.07292612
#            curFanOA.Fan_Power_Coefficient_4 = 0.943739823
#            curFanOA.Fan_Power_Coefficient_5 = 0.0
#            curFanOA.Air_Inlet_Node_Name = curZnNm + '_FurnOutNd'
#            curFanOA.Air_Outlet_Node_Name = curZnNm + '_ZnInletNd'

            # Fan:ConstantVolume (exhaust)
            curFanExh = idfVar.newidfobject("Fan:ConstantVolume".upper())
            curFanExh.Name = curZnNm + '_Exh_Fan'
            curFanExh.Availability_Schedule_Name = curHvacOpSchNm
            curFanExh.Fan_Total_Efficiency = 0.8
            curFanExh.Pressure_Rise = 125
            if curExhVol:
                curFanExh.Maximum_Flow_Rate = curExhVol #use the saved exhaust flow if present from Fan:ZoneExhast
            else:
                curFanExh.Maximum_Flow_Rate = 'autosize'
            curFanExh.Motor_Efficiency = 0.9
            curFanExh.Motor_In_Airstream_Fraction = 1.0
            curFanExh.Air_Inlet_Node_Name = curZnNm + '_HxExhOutNd'
            curFanExh.Air_Outlet_Node_Name = curZnNm + '_FanExhOutNd'

#            # Fan:VariableVolume (exhaust)
#            curFanExh = idfVar.newidfobject("Fan:VariableVolume".upper())
#            curFanExh.Name = curZnNm + '_Exh_Fan'
#            curFanExh.Availability_Schedule_Name = curHvacOpSchNm
#            curFanExh.Fan_Total_Efficiency = 0.8
#            curFanExh.Pressure_Rise = 125 # half inch
#            if curExhVol:
#                curFanExh.Maximum_Flow_Rate = curExhVol #use the saved exhaust flow if present from Fan:ZoneExhast
#            else:
#                curFanExh.Maximum_Flow_Rate = 'autosize'
#            curFanExh.Fan_Power_Minimum_Flow_Rate_Input_Method = 'Fraction'
#            curFanExh.Fan_Power_Minimum_Flow_Fraction = 0.25
#            curFanExh.Fan_Power_Minimum_Air_Flow_Rate = ''
#            curFanExh.Motor_Efficiency = 0.9
#            curFanExh.Motor_In_Airstream_Fraction = 1.0
#            curFanExh.Fan_Power_Coefficient_1 = 0.040759894
#            curFanExh.Fan_Power_Coefficient_2 = 0.08804497
#            curFanExh.Fan_Power_Coefficient_3 = -0.07292612
#            curFanExh.Fan_Power_Coefficient_4 = 0.943739823
#            curFanExh.Fan_Power_Coefficient_5 = 0.0
#            curFanExh.Air_Inlet_Node_Name = curZnNm + '_HxExhOutNd'
#            curFanExh.Air_Outlet_Node_Name = curZnNm + '_FanExhOutNd'
            # NodeList inlets
#            curNdLstIn = idfVar.newidfobject("NodeList".upper())
#            curNdLstIn.Name = curZnNm + '_InletNdLst'
#            curNdLstIn.Node_1_Name = curZnNm + '_ZnInletNd'
            #if a nodelist
            if zhvEqConn.Zone_Air_Inlet_Node_or_NodeList_Name in nodeListNms:
                curNdListIn = idfVar.getobject('NodeList'.upper(),zhvEqConn.Zone_Air_Inlet_Node_or_NodeList_Name)
                appendFieldValue(curNdListIn,curZnNm + '_ZnInletNd')
            else: #just a single node, create a nodelist and substitute that (apartmentmidrise)
                curNdListIn = idfVar.newidfobject("NodeList".upper())
                curNdListIn.Name = curZnNm + '_InletNdLst'
                curNdListIn.Node_1_Name = zhvEqConn.Zone_Air_Inlet_Node_or_NodeList_Name
                curNdListIn.Node_2_Name = curZnNm + '_ZnInletNd'
                zhvEqConn.Zone_Air_Inlet_Node_or_NodeList_Name = curZnNm + '_InletNdLst'
            #print curNdListIn
            # NodeList exhaust
            curNdLstExh = idfVar.newidfobject("NodeList".upper())
            curNdLstExh.Name = curZnNm + '_ExhNdLst'
            curNdLstExh.Node_1_Name = curZnNm + '_ZnOutletNd'
            # HeatExchanger:AirToAir:SensibleAndLatent
            curHxA2A = idfVar.newidfobject("HeatExchanger:AirToAir:SensibleAndLatent".upper())
            curHxA2A.Name = curZnNm + '_HX'
            curHxA2A.Availability_Schedule_Name = curHvacOpSchNm
            curHxA2A.Nominal_Supply_Air_Flow_Rate = 'autosize'
            curHxA2A.Sensible_Effectiveness_at_100_Heating_Air_Flow = 0.80
            curHxA2A.Latent_Effectiveness_at_100_Heating_Air_Flow = 0.78
            curHxA2A.Sensible_Effectiveness_at_75_Heating_Air_Flow = 0.84
            curHxA2A.Latent_Effectiveness_at_75_Heating_Air_Flow = 0.81
            curHxA2A.Sensible_Effectiveness_at_100_Cooling_Air_Flow = 0.80
            curHxA2A.Latent_Effectiveness_at_100_Cooling_Air_Flow = 0.74
            curHxA2A.Sensible_Effectiveness_at_75_Cooling_Air_Flow = 0.84
            curHxA2A.Latent_Effectiveness_at_75_Cooling_Air_Flow = 0.82
            curHxA2A.Supply_Air_Inlet_Node_Name =  curZnNm + '_OutAirNd'
            curHxA2A.Supply_Air_Outlet_Node_Name = curZnNm + '_CoolCoilInNd'
            curHxA2A.Exhaust_Air_Inlet_Node_Name = curZoneExhaustNodeName # was curZnNm + '_ZnOutletNd'
            curHxA2A.Exhaust_Air_Outlet_Node_Name = curZnNm + '_HxExhOutNd'
            curHxA2A.Nominal_Electric_Power = 10
            curHxA2A.Supply_Air_Outlet_Temperature_Control = 'No'
            curHxA2A.Heat_Exchanger_Type = 'Rotary'
            curHxA2A.Frost_Control_Type = 'None'
            curHxA2A.Threshold_Temperature = 1.7
            curHxA2A.Initial_Defrost_Time_Fraction = 0.083
            curHxA2A.Rate_of_Defrost_Time_Fraction_Increase = 0.012
            curHxA2A.Economizer_Lockout = 'No'
            # CoilSystem:Cooling:DX
            curCoilSysDX = idfVar.newidfobject("CoilSystem:Cooling:DX".upper())
            curCoilSysDX.Name = curZnNm + '_DXsys'
            curCoilSysDX.Availability_Schedule_Name = curHvacOpSchNm
            curCoilSysDX.DX_Cooling_Coil_System_Inlet_Node_Name = curZnNm + '_CoolCoilInNd'
            curCoilSysDX.DX_Cooling_Coil_System_Outlet_Node_Name = curZnNm + '_FurnInNd'
            curCoilSysDX.DX_Cooling_Coil_System_Sensor_Node_Name = curZnNm + '_FurnInNd'
            #if bldgCode != 'OutPatientHealthCare':
            #    curCoilSysDX.Cooling_Coil_Object_Type = 'Coil:Cooling:DX:TwoSpeed'
            #else:
            #    curCoilSysDX.Cooling_Coil_Object_Type = 'Coil:Cooling:DX:SingleSpeed'
            curCoilSysDX.Cooling_Coil_Object_Type = 'Coil:Cooling:DX:SingleSpeed'
            curCoilSysDX.Cooling_Coil_Name = curZnNm + '_DXcoil'
            curCoilSysDX.Dehumidification_Control_Type = 'None' #default
            curCoilSysDX.Run_on_Sensible_Load = 'Yes' #default
            curCoilSysDX.Run_on_Latent_Load = 'No' #default
            curCoilSysDX.Use_Outdoor_Air_DX_Cooling_Coil = 'Yes' #not the default but logical choice
            curCoilSysDX.Outdoor_Air_DX_Cooling_Coil_Leaving_Minimum_Air_Temperature = 2.0 #default
            # SetpointManager:Scheduled
            curStPtManCoilSys = idfVar.newidfobject("SetpointManager:Scheduled".upper())
            curStPtManCoilSys.Name = curZnNm + '_StPtManDXsys'
            curStPtManCoilSys.Control_Variable = 'Temperature'
            curStPtManCoilSys.Schedule_Name = origCoolNm
            curStPtManCoilSys.Setpoint_Node_or_NodeList_Name = curZnNm + '_FurnInNd'
#            if bldgCode != 'OutPatientHealthCare':
#                # Coil:Cooling:DX:TwoSpeed
#                curCoilCoolTwoDX = idfVar.newidfobject("Coil:Cooling:DX:TwoSpeed".upper())
#                curCoilCoolTwoDX.Name = curZnNm + '_DXcoil'
#                curCoilCoolTwoDX.Availability_Schedule_Name = curHvacOpSchNm
#                curCoilCoolTwoDX.High_Speed_Gross_Rated_Total_Cooling_Capacity = 'autosize'
#                curCoilCoolTwoDX.High_Speed_Rated_Sensible_Heat_Ratio = 'autosize'
#                curCoilCoolTwoDX.High_Speed_Gross_Rated_Cooling_COP = 4.97 #consistent with HCE16-DXcool - medium lennox
#                curCoilCoolTwoDX.High_Speed_Rated_Air_Flow_Rate = 'autosize'
#                curCoilCoolTwoDX.Unit_Internal_Static_Air_Pressure = 212 #consistent with HCE16-DXcool - medium lennox
#                curCoilCoolTwoDX.Air_Inlet_Node_Name = curZnNm + '_CoolCoilInNd'
#                curCoilCoolTwoDX.Air_Outlet_Node_Name = curZnNm + '_FurnInNd'
#                curCoilCoolTwoDX.Total_Cooling_Capacity_Function_of_Temperature_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFT'
#                curCoilCoolTwoDX.Total_Cooling_Capacity_Function_of_Flow_Fraction_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFF'
#                curCoilCoolTwoDX.Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
#                curCoilCoolTwoDX.Energy_Input_Ratio_Function_of_Flow_Fraction_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFFF'
#                curCoilCoolTwoDX.Part_Load_Fraction_Correlation_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_PLR'
#                curCoilCoolTwoDX.Low_Speed_Gross_Rated_Total_Cooling_Capacity = 'autosize'
#                curCoilCoolTwoDX.Low_Speed_Gross_Rated_Sensible_Heat_Ratio = 'autosize'
#                curCoilCoolTwoDX.Low_Speed_Gross_Rated_Cooling_COP = 13.67 #consistent with HCE16-DXcool - medium lennox
#                curCoilCoolTwoDX.Low_Speed_Rated_Air_Flow_Rate = 'autosize'
#                curCoilCoolTwoDX.Low_Speed_Total_Cooling_Capacity_Function_of_Temperature_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFT'
#                curCoilCoolTwoDX.Low_Speed_Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
#                curCoilCoolTwoDX.Condenser_Air_Inlet_Node_Name = curZnNm + '_CoilDXCondAirNd'
#            else:
#                 The following change to single speed DX was originally just for the OutPatientHealthCare but trying to use on all buildings
            # Coil:Cooling:DX:SingleSpeed
            curCoilCoolDX = idfVar.newidfobject("Coil:Cooling:DX:SingleSpeed".upper())
            curCoilCoolDX.Name = curZnNm + '_DXcoil'
            curCoilCoolDX.Availability_Schedule_Name = curHvacOpSchNm
            curCoilCoolDX.Gross_Rated_Total_Cooling_Capacity = 'autosize'
            curCoilCoolDX.Gross_Rated_Sensible_Heat_Ratio = 'autosize'
            curCoilCoolDX.Gross_Rated_Cooling_COP = 4.97 #consistent with HCE16-DXcool - medium lennox
            curCoilCoolDX.Rated_Air_Flow_Rate = 'autosize'
            curCoilCoolDX.Rated_Evaporator_Fan_Power_Per_Volume_Flow_Rate = ''
            curCoilCoolDX.Air_Inlet_Node_Name = curZnNm + '_CoolCoilInNd'
            curCoilCoolDX.Air_Outlet_Node_Name = curZnNm + '_FurnInNd'
            curCoilCoolDX.Total_Cooling_Capacity_Function_of_Temperature_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFT'
            curCoilCoolDX.Total_Cooling_Capacity_Function_of_Flow_Fraction_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFF'
            curCoilCoolDX.Energy_Input_Ratio_Function_of_Temperature_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
            curCoilCoolDX.Energy_Input_Ratio_Function_of_Flow_Fraction_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFFF'
            curCoilCoolDX.Part_Load_Fraction_Correlation_Curve_Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_PLR'
            curCoilCoolDX.Nominal_Time_for_Condensate_Removal_to_Begin = 0
            curCoilCoolDX.Ratio_of_Initial_Moisture_Evaporation_Rate_and_Steady_State_Latent_Capacity = 0
            curCoilCoolDX.Maximum_Cycling_Rate = 0
            curCoilCoolDX.Latent_Capacity_Time_Constant = 0
            curCoilCoolDX.Condenser_Air_Inlet_Node_Name = curZnNm + '_CoilDXCondAirNd'
            curCoilCoolDX.Condenser_Type = 'AirCooled'
            curCoilCoolDX.Evaporative_Condenser_Effectiveness = 0
            curCoilCoolDX.Evaporative_Condenser_Air_Flow_Rate = ''
            curCoilCoolDX.Evaporative_Condenser_Pump_Rated_Power_Consumption = 0
            curCoilCoolDX.Crankcase_Heater_Capacity = 0
            curCoilCoolDX.Maximum_Outdoor_DryBulb_Temperature_for_Crankcase_Heater_Operation = 10
            # Coil:Heating:Gas
            curFurn = idfVar.newidfobject('Coil:Heating:Gas'.upper())
            curFurn.Name = curZnNm + '_GasHt'
            curFurn.Availability_Schedule_Name = curHvacOpSchNm
            curFurn.Gas_Burner_Efficiency = 0.8
            curFurn.Nominal_Capacity = 'autosize'
            curFurn.Air_Inlet_Node_Name = curZnNm + '_FurnInNd'
            curFurn.Air_Outlet_Node_Name = curZnNm + '_FurnOutNd'
            # OutdoorAir:Node
            curOaNode = idfVar.newidfobject('OutdoorAir:Node'.upper())
            curOaNode.Name = curZnNm + '_OutAirNd'
            curOaNode.Height_Above_Ground = -1
            # OutdoorAir:Node
            curOaNode = idfVar.newidfobject('OutdoorAir:Node'.upper())
            curOaNode.Name = curZnNm + '_CoilDXCondAirNd'
            curOaNode.Height_Above_Ground = -1

    # curves from DX cooling measure
    capFT = idfVar.newidfobject('Curve:Biquadratic'.upper())
    capFT.Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFT'
    capFT.Coefficient1_Constant = 0.42415
    capFT.Coefficient2_x =        0.04426
    capFT.Coefficient3_x2 =      -0.00042
    capFT.Coefficient4_y =        0.00333
    capFT.Coefficient5_y2 =      -8e-05
    capFT.Coefficient6_xy =      -0.00021
    capFT.Minimum_Value_of_x =    2.0
    capFT.Maximum_Value_of_x =    30.0
    capFT.Minimum_Value_of_y =    10.0
    capFT.Maximum_Value_of_y =    65.0
    capFFF = idfVar.newidfobject('Curve:Quadratic'.upper())
    capFFF.Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_CapFF'
    capFFF.Coefficient1_Constant = 0.77136
    capFFF.Coefficient2_x =        0.34053
    capFFF.Coefficient3_x2 =      -0.11088
    capFFF.Minimum_Value_of_x =    0.75918
    capFFF.Maximum_Value_of_x =    1.13877
    eirFT = idfVar.newidfobject('Curve:Biquadratic'.upper())
    eirFT.Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFT'
    eirFT.Coefficient1_Constant = 1.23649
    eirFT.Coefficient2_x =       -0.02431
    eirFT.Coefficient3_x2 =       0.00057
    eirFT.Coefficient4_y =       -0.01434
    eirFT.Coefficient5_y2 =       0.00063
    eirFT.Coefficient6_xy =      -0.00038
    eirFT.Minimum_Value_of_x =    2.0
    eirFT.Maximum_Value_of_x =    30.0
    eirFT.Minimum_Value_of_y =    10.0
    eirFT.Maximum_Value_of_y =    65.0
    eirFFF = idfVar.newidfobject('Curve:Quadratic'.upper())
    eirFFF.Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_EIRFFF'
    eirFFF.Coefficient1_Constant = 1.2055
    eirFFF.Coefficient2_x =       -0.32953
    eirFFF.Coefficient3_x2 =       0.12308
    eirFFF.Minimum_Value_of_x =    0.75918
    eirFFF.Maximum_Value_of_x =    1.13877
    fPLR = idfVar.newidfobject('Curve:Quadratic'.upper())
    fPLR.Name = 'qqCoolCLennoxStandard10Ton_TGA120S2B_PLR'
    fPLR.Coefficient1_Constant = 0.771
    fPLR.Coefficient2_x =        0.229
    fPLR.Coefficient3_x2 =       0.0
    fPLR.Minimum_Value_of_x =    0.0
    fPLR.Maximum_Value_of_x =    1.0

def fixHospitalZoneSplitter(idfVar):
     # should only happen in hospital - fixes issue not introduced by measure but shows up as an error with this measure
    alhZnSpltrs = idfVar.idfobjects["AirLoopHVAC:ZoneSplitter".upper()]
    bldgs = idfVar.idfobjects['Building'.upper()]
    if 'Hospital' in bldgs[0].Name:
        for alhZnSpltr in alhZnSpltrs:
            if alhZnSpltr.Name == 'CAV_KITCHEN Supply Air Splitter':
                alhZnSpltr.Outlet_1_Node_Name = 'Kitchen_Flr_5 Inlet Node' #should reference node not nodelist - only difference is trailing 's'

def measHS29_UFAD(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS29','')
    adjustTransformerCapacity(theIdf,oldFileName)
    zoneToSys = associateZoneWithSys(theIdf)
    listUFADzones = zonesForUFAD(theIdf)
    addRoomAirUFAD(theIdf,listUFADzones)
    adjZoneStat(theIdf,listUFADzones)
    adjFanStatic(theIdf,listUFADzones,zoneToSys)
    adjChWtemp(theIdf,listUFADzones)
    modifyLightHeatToReturn(theIdf,listUFADzones)
    supPlenZones =  addModfiyPlenums(theIdf,listUFADzones)
    changeTerminalUnits(theIdf,listUFADzones)
    modifySupplyPath(theIdf,listUFADzones,zoneToSys,supPlenZones)
    adjSATandEcono(theIdf,listUFADzones,zoneToSys)                 #this might causing sizing to be insufficient
    theIdf.saveas(newFileName)

def zonesForUFAD(idfVar):
    #print 'zonesForUFAD'
    substringsForUFAD = ['Core', 'Perimeter', 'Class', 'Office']
    ufadZoneLst = []
    zones = idfVar.idfobjects['Zone'.upper()]
    for zone in zones:
        if doesContainTerms(zone.Name, substringsForUFAD):
            ufadZoneLst.append(zone)
    return ufadZoneLst

def doesContainTerms(term, posssubtermlst):
    for posssubterm in posssubtermlst:
        if posssubterm.upper() in term.upper():
            return True
    return False

def addRoomAirUFAD(idfVar,ufadZoneLst):
    ramTypes = idfVar.idfobjects['RoomAirModelType'.upper()]
    ramUfadInts = idfVar.idfobjects['RoomAirSettings:UnderFloorAirDistributionInterior'.upper()]
    ramUfadExts = idfVar.idfobjects['RoomAirSettings:UnderFloorAirDistributionExterior'.upper()]
    for ufadZone in ufadZoneLst:
        if isZoneExterior(idfVar,ufadZone):
            newRamType = idfVar.newidfobject("RoomAirModelType".upper())
            newRamType.Name = ufadZone.Name + '_RoomAirModel'
            newRamType.Zone_Name = ufadZone.Name
            newRamType.RoomAir_Modeling_Type = 'UnderFloorAirDistributionExterior'
            newRamType.Air_Temperature_Coupling_Strategy = 'DIRECT'
            newRamUfadExt = idfVar.newidfobject("RoomAirSettings:UnderFloorAirDistributionExterior".upper())
            newRamUfadExt.Zone_Name = ufadZone.Name
            newRamUfadExt.Number_of_Diffusers_per_Zone = 'Autocalculate'
            newRamUfadExt.Power_per_Plume = 'Autocalculate'
            newRamUfadExt.Design_Effective_Area_of_Diffuser = 'Autocalculate'
            newRamUfadExt.Diffuser_Slot_Angle_from_Vertical = 'Autocalculate'
            newRamUfadExt.Thermostat_Height = ''
            newRamUfadExt.Comfort_Height = ''
            newRamUfadExt.Temperature_Difference_Threshold_for_Reporting = 0.001
            newRamUfadExt.Floor_Diffuser_Type = 'LinearBarGrille'
            newRamUfadExt.Transition_Height = 1.7
            newRamUfadExt.Coefficient_A_in_formula_Kc__AGammaB__C__DGamma__EGamma2 = 'Autocalculate'
            newRamUfadExt.Coefficient_B_in_formula_Kc__AGammaB__C__DGamma__EGamma2 = 'Autocalculate'
            newRamUfadExt.Coefficient_C_in_formula_Kc__AGammaB__C__DGamma__EGamma2 = 'Autocalculate'
            newRamUfadExt.Coefficient_D_in_formula_Kc__AGammaB__C__DGamma__EGamma2 = 'Autocalculate'
            newRamUfadExt.Coefficient_E_in_formula_Kc__AGammaB__C__DGamma__EGamma2 = 'Autocalculate'
        else:
            newRamType = idfVar.newidfobject("RoomAirModelType".upper())
            newRamType.Name = ufadZone.Name + '_RoomAirModel'
            newRamType.Zone_Name = ufadZone.Name
            newRamType.RoomAir_Modeling_Type = 'UnderFloorAirDistributionInterior'
            newRamType.Air_Temperature_Coupling_Strategy = 'DIRECT'
            newRamUfadInt = idfVar.newidfobject("RoomAirSettings:UnderFloorAirDistributionInterior".upper())
            newRamUfadInt.Zone_Name = ufadZone.Name
            newRamUfadInt.Number_of_Diffusers = 'Autocalculate'
            newRamUfadInt.Power_per_Plume = 'Autocalculate'
            newRamUfadInt.Design_Effective_Area_of_Diffuser = 'Autocalculate'
            newRamUfadInt.Diffuser_Slot_Angle_from_Vertical = 'Autocalculate'
            newRamUfadInt.Thermostat_Height = ''
            newRamUfadInt.Comfort_Height = ''
            newRamUfadInt.Temperature_Difference_Threshold_for_Reporting = 0.001
            newRamUfadInt.Floor_Diffuser_Type = 'Swirl'
            newRamUfadInt.Transition_Height = 1.7
            newRamUfadInt.Coefficient_A = 'Autocalculate'
            newRamUfadInt.Coefficient_B = 'Autocalculate'
            newRamUfadInt.Coefficient_C = 'Autocalculate'
            newRamUfadInt.Coefficient_D = 'Autocalculate'
            newRamUfadInt.Coefficient_E = 'Autocalculate'
    #print "addRoomAirUFAD"

def isZoneExterior(idfVar,questZone):
    bldgSurfDets = idfVar.idfobjects["BuildingSurface:Detailed".upper()]
    feneSurfs = idfVar.idfobjects['FenestrationSurface:Detailed'.upper()]
    bldgSurfDetInZone = [sf for sf in bldgSurfDets if sf.Zone_Name == questZone.Name and sf.tilt == 90]
    bldgSurfDetInZoneNames = [sf.Name for sf in bldgSurfDetInZone]
    vertFeneInZone = [fene for fene in feneSurfs if fene.Building_Surface_Name in bldgSurfDetInZoneNames and fene.tilt == 90]
    if len(vertFeneInZone) > 0:
        return True
    else:
        return False


def adjZoneStat(idfVar,ufadZoneLst):
    zcStats = idfVar.idfobjects["ZoneControl:Thermostat".upper()]
    statDuals = idfVar.idfobjects["ThermostatSetpoint:DualSetpoint".upper()]
    schdComps = idfVar.idfobjects['Schedule:Compact'.upper()]
    ufadZoneNames = [zn.Name for zn in ufadZoneLst]
    statNames = [zc.Control_1_Name for zc in zcStats if zc.Zone_or_ZoneList_Name in ufadZoneNames]
    statSchNames = [st.Cooling_Setpoint_Temperature_Schedule_Name.upper() for st in statDuals if st.Name in statNames]
    uniqStatSchNameSet = set(statSchNames)
    uniqStatSchNames = list(uniqStatSchNameSet)
    uniqStatSchs = [sch for sch in schdComps if sch.Name.upper() in uniqStatSchNames]
    for uniqStatSch in uniqStatSchs:
        #print uniqStatSch
        for fld in uniqStatSch.fieldnames:
            fieldValue = uniqStatSch[fld]
            if fieldValue:
                if is_number(fieldValue):
                    uniqStatSch[fld] = float(fieldValue) + 0.61 # 0.61deltaC = 1.1deltaF
        #print uniqStatSch

def adjFanStatic(idfVar,ufadZoneLst,zoneToSysDict):
    sysNameForUfadZone = [zoneToSysDict[zn.Name] for zn in ufadZoneLst]
    ufadZoneNames = [zn.Name for zn in ufadZoneLst]
    sysNameForUfadZoneUniq = list(set(sysNameForUfadZone))
    branches = idfVar.idfobjects['Branch'.upper()]
    branchLists = idfVar.idfobjects['BRANCHLIST']
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    a2aHPs = idfVar.idfobjects["AirLoopHVAC:UnitaryHeatPump:AirToAir".upper()]
    fanVVs = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    fanOns = idfVar.idfobjects['Fan:OnOff'.upper()]
    airLoopForUFadZone = [al for al in airLoopHVACs if al.Name in sysNameForUfadZoneUniq]
    uBranchListNames = [al.Branch_List_Name for al in airLoopForUFadZone]
    uBranchNames = [bl.Branch_1_Name for bl in branchLists if bl.Name in uBranchListNames]
    uBranches = [br for br in branches if br.Name in uBranchNames]
    uFanNames = []
    for uBranch in uBranches:
        if uBranch.Component_1_Object_Type == 'Fan:VariableVolume':
            uFanNames.append(['Fan:VariableVolume',uBranch.Component_1_Name])
        if uBranch.Component_2_Object_Type == 'Fan:VariableVolume':
            uFanNames.append(['Fan:VariableVolume',uBranch.Component_2_Name])
        if uBranch.Component_3_Object_Type == 'Fan:VariableVolume':
            uFanNames.append(['Fan:VariableVolume',uBranch.Component_3_Name])
        if uBranch.Component_4_Object_Type == 'Fan:VariableVolume':
            uFanNames.append(['Fan:VariableVolume',uBranch.Component_4_Name])
        if uBranch.Component_5_Object_Type == 'Fan:VariableVolume':
            uFanNames.append(['Fan:VariableVolume',uBranch.Component_5_Name])
    uHPs = [hp for hp in a2aHPs if hp.Controlling_Zone_or_Thermostat_Location in ufadZoneNames]
    for uHP in uHPs:
        uFanNames.append([uHP.Supply_Air_Fan_Object_Type, uHP.Supply_Air_Fan_Name])
    for [fanObjName,fanName] in uFanNames:
        uFan = idfVar.getobject(fanObjName.upper(),fanName)
        origPressRise = float(uFan.Pressure_Rise)
 #       if origPressRise > 1300 and origPressRise < 1400:
 #           newPressRise = 875 #based on CBE
 #       elif origPressRise > 600 and origPressRise < 700:
 #           newPressRise = 250 #based on 5ZoneSupRetPlenVSATU.idf
 #       elif origPressRise > 700:
 #           newPressRise = origPressRise - 500 #seems to be approximate rule of thumb
 #       else:
 #           newPressRise = origPressRise
 #       newPressRise = 125 # an extremely low value suggested by the PMS during discussion of HDP05 measure
        if origPressRise > 1300:
            newPressRise = origPressRise - 360 #based on ASHRAE UFAD Guide and 5ZoneSupRetPlenVSATU.idf
        else:
            newPressRise = origPressRise/2     #to prevent if from being too low
        uFan.Pressure_Rise = newPressRise
        #print uFan.Name, origPressRise, newPressRise
    #print sysNameForUfadZoneUniq
    #print uBranchListNames
    #print uBranchNames
    #print uBranches
    #print uFanNames
    #print 'adjFanStatic'



def adjChWtemp(idfVar,ufadZoneLst):
    #find the chilled water loop
    chEIRs = idfVar.idfobjects["Chiller:Electric:EIR".upper()]
    chRefEIRs = idfVar.idfobjects["Chiller:Electric:ReformulatedEIR".upper()]
    chEIRNames = [chlr.Name for chlr in chEIRs]
    chRefEIRNames = [chlr.Name for chlr in chRefEIRs]
    plantLoopWChlrs = findPlantLoopsUsingObjNames(idfVar,chEIRNames + chRefEIRNames)
    #now find the schedules containing the chilled water setpoint temperature
    plantLoops = idfVar.idfobjects["PlantLoop".upper()]
    chWsetPtNodeNames = [pl.Loop_Temperature_Setpoint_Node_Name for pl in plantLoops if pl.Name in plantLoopWChlrs]
    setPtManSchds = idfVar.idfobjects["SetpointManager:Scheduled".upper()]
    chWsetPtManSchNms = [spms.Schedule_Name for spms in setPtManSchds if spms.Setpoint_Node_or_NodeList_Name in chWsetPtNodeNames]
    schdComps = idfVar.idfobjects['Schedule:Compact'.upper()]
    chWSchds = [sch for sch in schdComps if sch.Name in chWsetPtManSchNms]
    #print chWSchds
    for chWSchd in chWSchds:
        for fld in chWSchd.fieldnames:
            fieldValue = chWSchd[fld]
            if fieldValue:
                if is_number(fieldValue):
                    if float(fieldValue) < 11.1:
                        chWSchd[fld] = 10.0 # 10.0C = 50.0F based on same 5F change in SAT (original value was 6.7C which is 44.1F)
    #print 'adjChWtemp'

def findPlantLoopsUsingObjNames(idfVar, epObjNames):
    """
    Returns list of plantLoop names that contain branches that contain the names on the list of names provided
    """
    brchs = idfVar.idfobjects["Branch".upper()]
    brchLists = idfVar.idfobjects["BranchList".upper()]
    plantLoops = idfVar.idfobjects["PlantLoop".upper()]
    branchesWithObj = []
    selBranchLists = []
    selPlantLoops = []
    for brch in brchs:
        for fld in brch.fieldnames:
            if brch[fld] in epObjNames:
                branchesWithObj.append(brch.Name)
    for brchList in brchLists:
        for fld in brchList.fieldnames:
            if brchList[fld] in branchesWithObj:
                selBranchLists.append(brchList.Name)
    for plantLoop in plantLoops:
        if plantLoop.Plant_Side_Branch_List_Name in selBranchLists:
            selPlantLoops.append(plantLoop.Name)
    return selPlantLoops

def modifyLightHeatToReturn(idfVar,ufadZoneLst):
    ufadZoneNames = [zn.Name for zn in ufadZoneLst]
    lights = idfVar.idfobjects["Lights".upper()]
    ufadLights = [lt for lt in lights if lt.Zone_or_ZoneList_Name in ufadZoneNames]
    for ufadLight in ufadLights:
        ufadLight.Return_Air_Fraction = 0.30
        ufadLight.Fraction_Radiant = 0.37
        ufadLight.Fraction_Visible = 0.20

def addModfiyPlenums(idfVar,ufadZoneLst):
    heightOfSupplyPlenum = 0.4064 # 0.4064m = 16 inches
    heightOfReturnPlenum = 0.8128 # 0.8128m = 32 inches
    bldgSurfDets = idfVar.idfobjects["BuildingSurface:Detailed".upper()]
    feneSurfs = idfVar.idfobjects['FenestrationSurface:Detailed'.upper()]
    shadeZoneDets = idfVar.idfobjects['SHADING:ZONE:DETAILED']
    allCeilings =[sf for sf in bldgSurfDets if sf.Surface_Type.lower() == 'ceiling']
    zones = idfVar.idfobjects['Zone'.upper()]
    plenZones = [zn for zn in zones if zn.Part_of_Total_Floor_Area.upper() == 'NO' and zn.Name != 'Attic']
    plenZoneNames =[zn.Name for zn in plenZones]
    #print "plenum zones: ", plenZoneNames
    #shift the floor of the return (ceiling) plenum upwards (large and medium office only)
    zOldToNew = {}
    listOfSupPlenZones = []
    for zone in plenZones:
        wallPlenums = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name and sf.tilt == 90]
        wallPlenumNms = [sf.Name for sf in wallPlenums]
        #print "plenum exterior surfaces: ", wallPlenumNms
        ceilingNextToPlenums = [sf for sf in bldgSurfDets if sf.Outside_Boundary_Condition_Object == zone.Name]
        ceilingNextToPlenumNms = [sf.Name for sf in ceilingNextToPlenums]
        wallAndCeilings = wallPlenums + ceilingNextToPlenums
        #print "ceilings next to plenum:  ", ceilingNextToPlenumNms
        #determine floor height
        wallZs = [sf.Vertex_1_Z_coordinate for sf in wallPlenums]
        wallZs.extend([sf.Vertex_3_Z_coordinate for sf in wallPlenums])
        if len(wallZs) > 0:
            oldFloorZ = min(wallZs)
            oldCeilingZ = max(wallZs)
            oldFlr2ceil = oldCeilingZ - oldFloorZ
            #print "name, floor Z, ceiling Z, floor-to-ceiling height m, ft:    ", zone.Name, oldFloorZ, oldCeilingZ, oldFlr2ceil, oldFlr2ceil * 3.281
            if abs(oldFlr2ceil - 1.2192) < 0.01 : #if 4 feet high plenum
                newFlr2ceil = oldFlr2ceil - heightOfSupplyPlenum  # change it by the height of the
                newFloorZ = oldCeilingZ - newFlr2ceil
                zOldToNew[oldFloorZ] = newFloorZ #save the changes to the z-coordinate for later
                #print "newFloorZ:", newFloorZ
                for wallAndCeiling in wallAndCeilings:
                    #print wallAndCeiling.Vertex_1_Z_coordinate
                    if float(wallAndCeiling.Vertex_1_Z_coordinate) == oldFloorZ:
                        wallAndCeiling.Vertex_1_Z_coordinate = newFloorZ
                    if float(wallAndCeiling.Vertex_2_Z_coordinate) == oldFloorZ:
                        wallAndCeiling.Vertex_2_Z_coordinate = newFloorZ
                    if float(wallAndCeiling.Vertex_3_Z_coordinate) == oldFloorZ:
                        wallAndCeiling.Vertex_3_Z_coordinate = newFloorZ
                    if float(wallAndCeiling.Vertex_4_Z_coordinate) == oldFloorZ:
                        wallAndCeiling.Vertex_4_Z_coordinate = newFloorZ
    #print zOldToNew
    # now shift the zones with UFADs up 16"
    # make sure adjusts window heights if necessary
    for zone in ufadZoneLst:
        walls = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name and sf.tilt == 90]
        wallNames = [sf.Name for sf in walls]
        ceilings = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name and sf.Surface_Type == 'Ceiling']
        floors = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name and sf.Surface_Type == 'Floor']
        floorNames = [sf.Name for sf in floors]
        windows = [fene for fene in feneSurfs if fene.Building_Surface_Name in wallNames]
        shades = [shd for shd in shadeZoneDets if shd.Base_Surface_Name in wallNames]
        wallZs = [sf.Vertex_1_Z_coordinate for sf in walls]
        wallZs.extend([sf.Vertex_3_Z_coordinate for sf in walls])
        if len(wallZs) > 0:
            oldFloorZ = min(wallZs)
            oldCeilingZ = max(wallZs)
            oldFlr2ceil = oldCeilingZ - oldFloorZ
            # in every case create a supply plenum
            supPlenZone = idfVar.newidfobject('ZONE',zone.Name + '_SupplyPlenum')
            supPlenZone.Type = ''
            supPlenZone.Part_of_Total_Floor_Area = 'No'
            supPlenZone.Multiplier = zone.Multiplier
            listOfSupPlenZones.append(supPlenZone)
            for wall in walls:
                idfVar.copyidfobject(wall)
                bldgSurfDets[-1].Name = wall.Name + '_SupplyPlenum'
                bldgSurfDets[-1].Zone_Name = supPlenZone.Name
                if bldgSurfDets[-1].Outside_Boundary_Condition != 'Outdoors':
                    bldgSurfDets[-1].Outside_Boundary_Condition = 'Adiabatic'
                    bldgSurfDets[-1].Outside_Boundary_Condition_Object = ''
                if float(bldgSurfDets[-1].Vertex_1_Z_coordinate) == oldCeilingZ:
                    bldgSurfDets[-1].Vertex_1_Z_coordinate = oldFloorZ + heightOfSupplyPlenum
                if float(bldgSurfDets[-1].Vertex_2_Z_coordinate) == oldCeilingZ:
                    bldgSurfDets[-1].Vertex_2_Z_coordinate = oldFloorZ + heightOfSupplyPlenum
                if float(bldgSurfDets[-1].Vertex_3_Z_coordinate) == oldCeilingZ:
                    bldgSurfDets[-1].Vertex_3_Z_coordinate = oldFloorZ + heightOfSupplyPlenum
                if float(bldgSurfDets[-1].Vertex_4_Z_coordinate) == oldCeilingZ:
                    bldgSurfDets[-1].Vertex_4_Z_coordinate = oldFloorZ + heightOfSupplyPlenum
            for floor in floors:
                idfVar.copyidfobject(floor)
                bldgSurfDets[-1].Name = floor.Name + '_SupplyPlenum'
                bldgSurfDets[-1].Zone_Name = supPlenZone.Name
                if bldgSurfDets[-1].Outside_Boundary_Condition_Object == floor.Name:  #work around for surfaces that reference themselves
                    bldgSurfDets[-1].Outside_Boundary_Condition = 'Adiabatic'
                    bldgSurfDets[-1].Outside_Boundary_Condition_Object = ''
                floor.Outside_Boundary_Condition = 'Zone'
                floor.Outside_Boundary_Condition_Object = supPlenZone.Name
                floor.Construction_Name = 'qqRaisedFloorTile'
                # fix if second surface describing the floor as a ceiling in zone below
                ceilingsNextToFloors = [sf for sf in allCeilings if sf.Outside_Boundary_Condition_Object == floor.Name]
                for ceil in ceilingsNextToFloors:
                    ceil.Outside_Boundary_Condition_Object = floor.Name + '_SupplyPlenum'
            # depending on the height of the zone, shift the heights of the old walls (not including the plenum walls)
            if abs(oldFlr2ceil - 2.744) < 0.01: #if 9 feet high then shift the floor and walls (large office, medium office with ceiling plenum)
                shiftSurfaceZ(walls,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(windows,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(shades,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(floors,heightOfSupplyPlenum,0)
            elif abs(oldFlr2ceil - 3.05) < 0.01: #if 10 feet high (small office without ceiling plenum)
                shiftSurfaceZ(walls,heightOfSupplyPlenum,0)
                shiftSurfaceZ(windows,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(shades,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(floors,heightOfSupplyPlenum,0)
            elif abs(oldFlr2ceil - 4.0) < 0.01: #if 13 feet high (schools without ceiling plenum)
                #   shiftSurfaceZ(walls,heightOfSupplyPlenum,-heightOfReturnPlenum)  #for now do not create return plenum
                shiftSurfaceZ(walls,heightOfSupplyPlenum,0)  #do we do this or just ignore the
                shiftSurfaceZ(windows,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(shades,heightOfSupplyPlenum,heightOfSupplyPlenum)
                shiftSurfaceZ(floors,heightOfSupplyPlenum,0)
                # shiftSurfaceZ(ceilings,-heightOfReturnPlenum,0) #for now do not create return plenum
    #make the floor tiles
    flrTileCons = idfVar.newidfobject("Construction".upper(),'qqRaisedFloorTile')
    flrTileCons.Outside_Layer = 'qqRaisedFloorTileMaterial'
    flrTileMat = idfVar.newidfobject("Material".upper(),'qqRaisedFloorTileMaterial')
    # material based on CBE example file
    flrTileMat.Roughness = 'Rough'
    flrTileMat.Thickness = 0.0406908
    flrTileMat.Conductivity = 0.2359
    flrTileMat.Density = 1185.37
    flrTileMat.Specific_Heat = 669.44
    flrTileMat.Thermal_Absorptance = 0.9
    flrTileMat.Solar_Absorptance = 0.75
    flrTileMat.Visible_Absorptance = 0.75
    return listOfSupPlenZones

def shiftSurfaceZ(surfs,bottomOffset,topOffset):
    for sf in surfs:
        sfZs =[sf.Vertex_1_Z_coordinate, sf.Vertex_3_Z_coordinate]
        minZ = min(sfZs)
        maxZ = max(sfZs)
        if minZ != maxZ:   #vertical wall
            #bottom of wall
            if float(sf.Vertex_1_Z_coordinate) == minZ:
                sf.Vertex_1_Z_coordinate = minZ + bottomOffset
            if float(sf.Vertex_2_Z_coordinate) == minZ:
                sf.Vertex_2_Z_coordinate = minZ + bottomOffset
            if float(sf.Vertex_3_Z_coordinate) == minZ:
                sf.Vertex_3_Z_coordinate = minZ + bottomOffset
            if float(sf.Vertex_4_Z_coordinate) == minZ:
                sf.Vertex_4_Z_coordinate = minZ + bottomOffset
            #top of wall
            if float(sf.Vertex_1_Z_coordinate) == maxZ:
                sf.Vertex_1_Z_coordinate = maxZ + topOffset
            if float(sf.Vertex_2_Z_coordinate) == maxZ:
                sf.Vertex_2_Z_coordinate = maxZ + topOffset
            if float(sf.Vertex_3_Z_coordinate) == maxZ:
                sf.Vertex_3_Z_coordinate = maxZ + topOffset
            if float(sf.Vertex_4_Z_coordinate) == maxZ:
                sf.Vertex_4_Z_coordinate = maxZ + topOffset
        else:  #horizontal floor or ceiling only apply the bottomOffset
            if float(sf.Vertex_1_Z_coordinate) == minZ:
                sf.Vertex_1_Z_coordinate = minZ + bottomOffset
            if float(sf.Vertex_2_Z_coordinate) == minZ:
                sf.Vertex_2_Z_coordinate = minZ + bottomOffset
            if float(sf.Vertex_3_Z_coordinate) == minZ:
                sf.Vertex_3_Z_coordinate = minZ + bottomOffset
            if float(sf.Vertex_4_Z_coordinate) == minZ:
                sf.Vertex_4_Z_coordinate = minZ + bottomOffset

def changeTerminalUnits(idfVar,ufadZoneLst):
    znHvacEqConns = idfVar.idfobjects['ZoneHVAC:EquipmentConnections'.upper()]
    znHvacEqLists = idfVar.idfobjects['ZoneHVAC:EquipmentList'.upper()]
    znHvacAirDistUnts = idfVar.idfobjects['ZoneHVAC:AirDistributionUnit'.upper()]
    airTermSdVavRhs = idfVar.idfobjects['AirTerminal:SingleDuct:VAV:Reheat'.upper()]
    #airTermSdUncs = idfVar.idfobjects['AirTerminal:SingleDuct:Uncontrolled'.upper()]
    #print airTermSdUncs
    airTermSdVariSpdFans = idfVar.idfobjects['AirTerminal:SingleDuct:VAV:Reheat:VariableSpeedFan'.upper()]
    coilHtElecs = idfVar.idfobjects['Coil:Heating:Electric'.upper()]
    coilHtWtrs = idfVar.idfobjects['Coil:Heating:Water'.upper()]
    fanVVs = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    coilHtElecNms = [cl.Name for cl in coilHtElecs]
    coilHtWtrNms = [cl.Name for cl in coilHtWtrs]
    ufadZoneNames = [zn.Name for zn in ufadZoneLst]
    ufadZnHvacEqConns = [ec for ec in znHvacEqConns if ec.Zone_Name in ufadZoneNames]
    #print ufadZnHvacEqConns
    ufadEqListNames = [ec.Zone_Conditioning_Equipment_List_Name for ec in ufadZnHvacEqConns]
    ufadZnHvacEqLists = [el for el in znHvacEqLists if el.Name in ufadEqListNames]
    ufadZnHvacEq1Nms = [el.Zone_Equipment_1_Name for el in ufadZnHvacEqLists]
    #print ufadZnHvacEqLists
    # two types of objects are referenced in ZoneHVAC:EquipmentList for the set of buildings examined:
    #   ZoneHVAC:AirDistributionUnit
    #   AirTerminal:SingleDuct:Uncontrolled (small office)
    #
    # work with ZoneHVAC:AirDistributionUnit
    ufadAduNms = [el.Zone_Equipment_1_Name for el in ufadZnHvacEqLists if el.Zone_Equipment_1_Object_Type == 'ZoneHVAC:AirDistributionUnit']
    ufadZnHvacAirDistUnts = [adu for adu in znHvacAirDistUnts if adu.Name in ufadAduNms]
    ufadVAVrhNms = [adu.Air_Terminal_Name for adu in ufadZnHvacAirDistUnts if adu.Air_Terminal_Object_Type == 'AirTerminal:SingleDuct:VAV:Reheat']
    ufadAirTermSdVavRhs = [vav for vav in airTermSdVavRhs if vav.Name in ufadVAVrhNms]
    #print ufadAirTermSdVavRhs
    for ufadAirTermSdVavRh in ufadAirTermSdVavRhs:
        airTermVariSpdFan = idfVar.newidfobject('AirTerminal:SingleDuct:VAV:Reheat:VariableSpeedFan'.upper(),ufadAirTermSdVavRh.Name)
        airTermVariSpdFan.Availability_Schedule_Name = ufadAirTermSdVavRh.Availability_Schedule_Name
        airTermVariSpdFan.Maximum_Cooling_Air_Flow_Rate = ufadAirTermSdVavRh.Maximum_Air_Flow_Rate
        airTermVariSpdFan.Maximum_Heating_Air_Flow_Rate = ufadAirTermSdVavRh.Maximum_Air_Flow_Rate
        airTermVariSpdFan.Zone_Minimum_Air_Flow_Fraction = ufadAirTermSdVavRh.Constant_Minimum_Air_Flow_Fraction
        airTermVariSpdFan.Air_Inlet_Node_Name = ufadAirTermSdVavRh.Air_Inlet_Node_Name + '_FromSupPlenZone'
        airTermVariSpdFan.Air_Outlet_Node_Name = ufadAirTermSdVavRh.Air_Outlet_Node_Name
        airTermVariSpdFan.Fan_Object_Type = 'Fan:VariableVolume'
        airTermVariSpdFan.Fan_Name = ufadAirTermSdVavRh.Name + '_fan'
        airTermVariSpdFan.Maximum_Hot_Water_or_Steam_Flow_Rate = ufadAirTermSdVavRh.Maximum_Hot_Water_or_Steam_Flow_Rate
        airTermVariSpdFan.Minimum_Hot_Water_or_Steam_Flow_Rate = ufadAirTermSdVavRh.Minimum_Hot_Water_or_Steam_Flow_Rate
        airTermVariSpdFan.Heating_Convergence_Tolerance = ufadAirTermSdVavRh.Convergence_Tolerance
        #heating coil
        airTermVariSpdFan.Heating_Coil_Object_Type = ufadAirTermSdVavRh.Reheat_Coil_Object_Type
        airTermVariSpdFan.Heating_Coil_Name = ufadAirTermSdVavRh.Reheat_Coil_Name
        if ufadAirTermSdVavRh.Reheat_Coil_Object_Type == 'Coil:Heating:Electric':
            ufadCoilHtElecs = [coil for coil in coilHtElecs if coil.Name == ufadAirTermSdVavRh.Reheat_Coil_Name]
            airTermVariSpdFan.Heating_Coil_Air_Inlet_Node_Name = ufadCoilHtElecs[0].Air_Inlet_Node_Name
            airTermVariSpdFan.Hot_Water_or_Steam_Inlet_Node_Name = ''
        elif ufadAirTermSdVavRh.Reheat_Coil_Object_Type == 'Coil:Heating:Water':
            ufadCoilHtWtrs = [coil for coil in coilHtWtrs if coil.Name == ufadAirTermSdVavRh.Reheat_Coil_Name]
            airTermVariSpdFan.Heating_Coil_Air_Inlet_Node_Name = ufadCoilHtWtrs[0].Air_Inlet_Node_Name
            airTermVariSpdFan.Hot_Water_or_Steam_Inlet_Node_Name = ufadCoilHtWtrs[0].Water_Inlet_Node_Name
        #fan
        newZoneFan = idfVar.newidfobject('Fan:VariableVolume'.upper(),airTermVariSpdFan.Fan_Name)
        newZoneFan.Availability_Schedule_Name = ufadAirTermSdVavRh.Availability_Schedule_Name
        newZoneFan.Fan_Total_Efficiency = 0.75 #was 0.7 #from 5ZoneSupRetPlenVSATU.idf
        newZoneFan.Pressure_Rise = 125.0      #from 5ZoneSupRetPlenVSATU.idf
        newZoneFan.Maximum_Flow_Rate = 'autosize'
        newZoneFan.Fan_Power_Minimum_Flow_Rate_Input_Method = 'FixedFlowRate'
        newZoneFan.Fan_Power_Minimum_Flow_Fraction = ''
        newZoneFan.Fan_Power_Minimum_Air_Flow_Rate = 0.00000000001  #from CBE UFAD-model.idf
        newZoneFan.Motor_Efficiency = 0.9
        newZoneFan.Motor_In_Airstream_Fraction = 1.0
        newZoneFan.Fan_Power_Coefficient_1 = -0.0065 #from CBE UFAD-model.idf
        newZoneFan.Fan_Power_Coefficient_2 = 0.1983  #from CBE UFAD-model.idf
        newZoneFan.Fan_Power_Coefficient_3 = -0.4837 #from CBE UFAD-model.idf
        newZoneFan.Fan_Power_Coefficient_4 = 1.2976  #from CBE UFAD-model.idf
        newZoneFan.Fan_Power_Coefficient_5 = 0       #from CBE UFAD-model.idf
        newZoneFan.Air_Inlet_Node_Name = airTermVariSpdFan.Air_Inlet_Node_Name
        newZoneFan.Air_Outlet_Node_Name = airTermVariSpdFan.Heating_Coil_Air_Inlet_Node_Name
        newZoneFan.EndUse_Subcategory = 'Zone Fans'
    for ufadZnHvacAirDistUnt in ufadZnHvacAirDistUnts:
        ufadZnHvacAirDistUnt.Air_Terminal_Object_Type = 'AirTerminal:SingleDuct:VAV:Reheat:VariableSpeedFan'
    #remove the AirTerminal:SingleDuct:VAV:Reheat that have been replaced
    # multiple methods did not work so used the simple python "del" command but since taking them from a list needed to do it from the end of the list to the beginning
    #airTermSdVavRhs[:] = []
    #ufadAirTermSdVavRhs[:] =[]
    for i, airTermSdVavRh in reversed(list(enumerate(airTermSdVavRhs))):
        #print i, airTermSdVavRh.Name
        if airTermSdVavRh.Name in ufadVAVrhNms:
            del airTermSdVavRhs[i]
    # work with AirTerminal:SingleDuct:Uncontrolled (small office)
    # ufadSdUncNms = [el.Zone_Equipment_1_Name for el in ufadZnHvacEqLists if el.Zone_Equipment_1_Object_Type == 'AirTerminal:SingleDuct:Uncontrolled']
    # do not bother since small office was dropped.

def modifySupplyPath(idfVar,ufadZoneLst,zoneToSysDict,listOfSupPlenZones):
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    supPaths = idfVar.idfobjects["AirLoopHVAC:SupplyPath".upper()]
    zoneSpltrs = idfVar.idfobjects["AirLoopHVAC:ZoneSplitter".upper()]
    supPlenums = idfVar.idfobjects["AirLoopHVAC:SupplyPlenum".upper()]
    airTermVariSpdFans = idfVar.idfobjects["AIRTERMINAL:SINGLEDUCT:VAV:REHEAT:VARIABLESPEEDFAN"]
    airTermInletNms = [atv.Air_Inlet_Node_Name for atv in airTermVariSpdFans]
    ufadZoneNames = [zn.Name for zn in ufadZoneLst]
    outletNodeNames = []
    #create list of zonesplitter outlet node names
    for zoneSpltr in zoneSpltrs:
        for fld in zoneSpltr.fieldnames:
            fieldValue = zoneSpltr[fld]
            if 'Outlet' in fld and fieldValue:
                outletNodeNames.append(fieldValue)
    #for each supply plenum zone created add a AirLoopHVAC:SupplyPlenum object
    for znNm in ufadZoneNames:
        newSupPlenum = idfVar.newidfobject('AirLoopHVAC:SupplyPlenum'.upper(),znNm + '_hvacSupplyPlenum')
        newSupPlenum.Zone_Name = znNm + '_SupplyPlenum'
        newSupPlenum.Zone_Node_Name = znNm + '_SupplyPlenumNode'
        inletNodeUsed =''
        for nm in airTermInletNms:
            if znNm in nm:
                inletNodeUsed = nm
        for nm in outletNodeNames:
            if znNm in nm:
                outletNodeUsed = nm
        newSupPlenum.Inlet_Node_Name = outletNodeUsed
        newSupPlenum.Outlet_1_Node_Name = inletNodeUsed
        sys = zoneToSysDict[znNm]
        for supPath in supPaths:
            for airLoop in airLoopHVACs:
                if airLoop.Name == sys:
                    if supPath.Supply_Air_Path_Inlet_Node_Name == airLoop.Demand_Side_Inlet_Node_Names:
                        appendFieldValue(supPath,'AirLoopHVAC:SupplyPlenum')
                        appendFieldValue(supPath,znNm + '_hvacSupplyPlenum')

def adjSATandEcono(idfVar,ufadZoneLst,zoneToSysDict):
    newSAT = 15.56 # was 12.8C (55F) changed to 15.56 (60F) based on UFAD Guide and CBE example
    sysNameForUfadZone = [zoneToSysDict[zn.Name] for zn in ufadZoneLst]
    sizSyss = idfVar.idfobjects["Sizing:System".upper()]
    ufadSizeSys = [ssz for ssz in sizSyss if ssz.AirLoop_Name in sysNameForUfadZone]
    for ssz in ufadSizeSys:
        vSAT = ssz.Central_Cooling_Design_Supply_Air_Temperature
        if is_number(vSAT):
            if vSAT < newSAT:
                ssz.Central_Cooling_Design_Supply_Air_Temperature  = newSAT
        vPreClT = ssz.Precool_Design_Temperature
        if is_number(vPreClT):
            if vPreClT < newSAT:
                ssz.Precool_Design_Temperature  = newSAT
    sizZones = idfVar.idfobjects["Sizing:Zone".upper()]
    ufadSizeZones = [zsz for zsz in sizZones if zsz.Zone_or_ZoneList_Name in ufadZoneLst]
    for zsz in ufadSizeZones:
        vSAT = zsz.Zone_Cooling_Design_Supply_Air_Temperature
        if is_number(vSAT):
            if vSAT < newSAT:
                zsz.Zone_Cooling_Design_Supply_Air_Temperature  = newSAT
    #SetpointManager:OutdoorAirReset (Secondary school)
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    supSideOutNdNms = [al.Supply_Side_Outlet_Node_Names for al in airLoopHVACs if al.Name in sysNameForUfadZone]
    setPtManOAResets = idfVar.idfobjects["SetpointManager:OutdoorAirReset".upper()]
    ufadSetPtManORAResets = [spm for spm in setPtManOAResets if spm.Setpoint_Node_or_NodeList_Name in supSideOutNdNms]
    for ufadSetPtManORAReset in ufadSetPtManORAResets:
        setPtLo = ufadSetPtManORAReset.Setpoint_at_Outdoor_Low_Temperature
        setPtHi = ufadSetPtManORAReset.Setpoint_at_Outdoor_High_Temperature
        ufadSetPtManORAReset.Setpoint_at_Outdoor_High_Temperature = newSAT
        if is_number(setPtHi) and is_number(setPtLo):
            ufadSetPtManORAReset.Setpoint_at_Outdoor_Low_Temperature = newSAT + (float(setPtLo) - float(setPtHi)) #make setpt at low temperature the same difference as before
    #SetpointManager:SingleZone:Reheat (office small)
    setPtManSZrehts = idfVar.idfobjects["SetpointManager:SingleZone:Reheat".upper()]
    ufadSetPtManSZrehts = [spm for spm in setPtManSZrehts if spm.Setpoint_Node_or_NodeList_Name in supSideOutNdNms]
    for ufadSetPtManSZreht in ufadSetPtManSZrehts:
        ufadSetPtManSZreht.Minimum_Supply_Air_Temperature = newSAT
    #SetpointManager:WarmestTemperatureFlow (probably not used but a SAT value was found by non-ufad system)
    setPtManWrmTempFlws = idfVar.idfobjects["SetpointManager:WarmestTemperatureFlow".upper()]
    ufadSetPtManWrmTempFlws = [spm for spm in setPtManWrmTempFlws if spm.Setpoint_Node_or_NodeList_Name in supSideOutNdNms]
    for ufadSetPtManWrmTempFlw in ufadSetPtManWrmTempFlws:
        ufadSetPtManWrmTempFlw.Minimum_Setpoint_Temperature = newSAT


def measHV06_MixVent(oldFileName, newFileName, bldgCode, cityCode, optionCode,minOutTemp):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HV06-' + str(minOutTemp),'')
    adjustTransformerCapacity(theIdf,oldFileName)
    areaMult = 1
    addWindStackObjects(theIdf,minOutTemp,areaMult)
    addAvailManHybridVentObjects(theIdf,minOutTemp)
    theIdf.saveas(newFileName)

def addWindStackObjects(idfVar,minOutTemp,areaMult):
    # For every wall in a zone with occupants add a ZoneVentilation:WindandStackOpenArea with an area of the
    # greater of 10% or the window-to-wall-ratio. This implies that louvers are used on exterior walls that
    # have no windows. It also implies that for interior zones that ducting and air scoops are used.
    zones = idfVar.idfobjects["Zone".upper()]
    bldgSurfs = idfVar.idfobjects["BuildingSurface:Detailed".upper()]
    feneSurfs = idfVar.idfobjects['FenestrationSurface:Detailed'.upper()]
    znVntWindStacks = idfVar.idfobjects['ZoneVentilation:WindandStackOpenArea'.upper()]
    peoples = idfVar.idfobjects['People'.upper()]
    zonCtrlThmoStats = idfVar.idfobjects['ZoneControl:Thermostat'.upper()]
    thmoStatDualSets = idfVar.idfobjects['ThermostatSetpoint:DualSetpoint'.upper()]
    occZones = [people.Zone_or_ZoneList_Name for people in peoples]
    feneAreaByWall = {}
    for bldgSurf in bldgSurfs:
        wallArea = bldgSurf.area
        feneArea = 0.0
        for feneSurf in feneSurfs:
            if feneSurf.Building_Surface_Name == bldgSurf.Name:
                feneArea = feneArea + feneSurf.area
        if feneArea < wallArea:
            feneAreaByWall[bldgSurf.Name] = feneArea
        else:
            feneAreaByWall[bldgSurf.Name] = wallArea
    for zone in zones:
        if zone.Name in occZones:
            #determine the name of the heating thermostat schedule
            htSetPtSch = 'HTGSETP_SCH' #this is a common name if the following does not work
            for zonCtrlThmoStat in zonCtrlThmoStats:
                if zone.Name == zonCtrlThmoStat.Zone_or_ZoneList_Name:
                    cntrlName1 = zonCtrlThmoStat.Control_1_Name
                    for thmoStatDualSet in thmoStatDualSets:
                        if thmoStatDualSet.Name == cntrlName1:
                            htSetPtSch = thmoStatDualSet.Heating_Setpoint_Temperature_Schedule_Name
            areaOfZone = modeleditor.zonearea(idfVar, zone.Name)
            #determine the opening area, azimuth and height for surfaces in the zone
            feneAreaOrientHeightByWallinZone = []
            zoneHt = 3 #default value should usually be calculated below.
            for bldgSurf in bldgSurfs:
                if bldgSurf.Zone_Name == zone.Name:
                    if abs(bldgSurf.tilt - 90.0) < 0.1: #test if vertical wall
                        wallHeight = abs(bldgSurf.Vertex_1_Z_coordinate - bldgSurf.Vertex_3_Z_coordinate)
                        feneArea = feneAreaByWall[bldgSurf.Name]
                        if feneArea > 0:
                            feneAreaOrientHeightByWallinZone.append([feneArea,bldgSurf.azimuth,wallHeight])
                        else:
                            zoneHt = wallHeight
            if not feneAreaOrientHeightByWallinZone:
                feneAreaOrientHeightByWallinZone.append([areaOfZone * 0.05, 270,zoneHt] ) #if no windows, assume an opening of 5% of the floor area facing west.
            for indx,f in enumerate(feneAreaOrientHeightByWallinZone):
                openingArea = f[0]
                surfAzimuth = f[1]
                zoneHeight = f[2]
                idfVar.newidfobject('ZoneVentilation:WindandStackOpenArea'.upper())
                znVntWindStacks[-1].Name = zone.Name + '_WindAndStack_' + str(indx)
                znVntWindStacks[-1].Zone_Name = zone.Name
                znVntWindStacks[-1].Opening_Area = openingArea * areaMult
                znVntWindStacks[-1].Opening_Area_Fraction_Schedule_Name = 'qqAlways_1'
                znVntWindStacks[-1].Opening_Effectiveness = 'Autocalculate'
                znVntWindStacks[-1].Effective_Angle = surfAzimuth
                znVntWindStacks[-1].Height_Difference = 0.5 * wallHeight #assume stack affect of half the wall height
                znVntWindStacks[-1].Discharge_Coefficient_for_Opening = 'Autocalculate'
                znVntWindStacks[-1].Minimum_Indoor_Temperature = ''
                znVntWindStacks[-1].Minimum_Indoor_Temperature_Schedule_Name = htSetPtSch
                znVntWindStacks[-1].Maximum_Indoor_Temperature = ''
                znVntWindStacks[-1].Maximum_Indoor_Temperature_Schedule_Name = ''
                znVntWindStacks[-1].Delta_Temperature = '0.1'
                znVntWindStacks[-1].Delta_Temperature_Schedule_Name = ''
                znVntWindStacks[-1].Minimum_Outdoor_Temperature = minOutTemp
                znVntWindStacks[-1].Minimum_Outdoor_Temperature_Schedule_Name = ''
                znVntWindStacks[-1].Maximum_Outdoor_Temperature = ''
                znVntWindStacks[-1].Maximum_Outdoor_Temperature_Schedule_Name = ''
                znVntWindStacks[-1].Maximum_Wind_Speed = ''
    addAlways1(idfVar)

def addAvailManHybridVentObjects(idfVar,minOutTemp):
    zoneToSys = associateZoneWithSys(idfVar)
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    availHybrids = idfVar.idfobjects["AvailabilityManager:HybridVentilation".upper()]
    bldgs = idfVar.idfobjects['Building'.upper()]
    peoples = idfVar.idfobjects['People'.upper()]
    occZones = [people.Zone_or_ZoneList_Name for people in peoples]
    for airLoopHVAC in airLoopHVACs:
        curName = ''
        for zn in zoneToSys.keys():
            if zoneToSys[zn] == airLoopHVAC.Name:
                if zn in occZones:
                    curName = zn
                    break
        if curName and 'datacenter' not in airLoopHVAC.Name.lower():
            idfVar.newidfobject('AvailabilityManager:HybridVentilation'.upper())
            availHybrids[-1].Name = airLoopHVAC.Name + '_AvailManHybridVent'
            availHybrids[-1].HVAC_Air_Loop_Name = airLoopHVAC.Name
            availHybrids[-1].Controlled_Zone_Name = curName
            if not (airLoopHVAC.Name == 'VAV WITH REHEAT' and 'Large Hotel' in bldgs[0].Name):
                availHybrids[-1].Ventilation_Control_Mode_Schedule_Name = 'qqAlways_1' #always 1 which is temperature control
            else:
                availHybrids[-1].Ventilation_Control_Mode_Schedule_Name = 'qqAlways_0' #turn off central control for large hotel system with laundry
                addAlways0(idfVar)
            availHybrids[-1].Use_Weather_File_Rain_Indicators = 'Yes'
            availHybrids[-1].Maximum_Wind_Speed = ''
            availHybrids[-1].Minimum_Outdoor_Temperature = minOutTemp
            availHybrids[-1].Maximum_Outdoor_Temperature = ''
            availHybrids[-1].Minimum_Outdoor_Enthalpy = 1.0       #not used but a value needs to appear
            availHybrids[-1].Maximum_Outdoor_Enthalpy = 299000.0  #not used but a value needs to appear
            availHybrids[-1].Minimum_Outdoor_Dewpoint = ''
            availHybrids[-1].Maximum_Outdoor_Dewpoint = ''
            availHybrids[-1].Minimum_Outdoor_Ventilation_Air_Schedule_Name = 'qqAlways_1'  #not used since only when vent mode is 4
            availHybrids[-1].Opening_Factor_Function_of_Wind_Speed_Curve_Name = ''
            availHybrids[-1].AirflowNetwork_Control_Type_Schedule_Name = ''
            availHybrids[-1].Simple_Airflow_Control_Type_Schedule_Name = 'qqAlways_1'
            availHybrids[-1].ZoneVentilation_Object_Name = curName + '_WindAndStack_0'  #always reference the first WindAndStack in the zone

def measHS18_RadDOAS(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS18','')
    adjustTransformerCapacity(theIdf,oldFileName)
    convertToSimpleWaterHeaters(theIdf)
    nameOfSchedule = retainOperatingScheduleNames(theIdf)
    deleteEMSforHVAC(theIdf)
    deleteHVAC(theIdf, 'HS18_RadDOAS')
    #shortRunPeriod(theIdf,7)
    modifySurfacesConsMat(theIdf)
    addDOAS(theIdf,nameOfSchedule,'HS18_RadDOAS')  #still need to fix nodes and main supply branch
    addHotWaterLoop(theIdf,'HS18_RadDOAS')
    addChilledWaterLoop(theIdf,'HS18_RadDOAS')
    fixZeroBranches(theIdf)
    fixRefrigRackAirInletNode(theIdf)
    #showNamesOfAllObjects(theIdf)
    theIdf.saveas(newFileName)

def deleteEMSforHVAC(idfVar):
    # EnergyManagementSystem:Sensor
    emsSensors = idfVar.idfobjects['EnergyManagementSystem:Sensor'.upper()]
    objs = idfVar.idfobjects['ZoneHVAC:EquipmentConnections'.upper()]
    outVarNamesToDelete = [obj.Zone_Air_Node_Name.lower() for obj in objs]
    objs = idfVar.idfobjects['Controller:OutdoorAir'.upper()]
    outVarNamesToDelete.extend([obj.Actuator_Node_Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Coil:Heating:Gas'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Coil:Cooling:DX:TwoSpeed'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['CoilSystem:Cooling:DX'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['COIL:COOLING:WATERTOAIRHEATPUMP:EQUATIONFIT'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Fan:OnOff'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    outVarNamesToDelete.extend([obj.Supply_Side_Outlet_Node_Names.lower() for obj in objs])
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Humidifier:Steam:Electric'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    outVarNamesToDelete.extend([obj.Air_Outlet_Node_Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Coil:Heating:WaterToAirHeatPump:EquationFit'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Coil:Heating:Water'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['PlantLoop'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Chiller:Electric:ReformulatedEIR'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Boiler:HotWater'.upper()]
    outVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['SetpointManager:MixedAir'.upper()]
    outVarNamesToDelete.extend([obj.Setpoint_Node_or_NodeList_Name.lower() for obj in objs])
    outVarNamesToDelete.extend([obj.Fan_Outlet_Node_Name.lower() for obj in objs])
    objs = idfVar.idfobjects['SetpointManager:SingleZone:Humidity:Minimum'.upper()]
    outVarNamesToDelete.extend([obj.Setpoint_Node_or_NodeList_Name.lower() for obj in objs])
    objs = idfVar.idfobjects['HeaderedPumps:VariableSpeed'.upper()]
    outVarNamesToDelete.extend([obj.Inlet_Node_Name.lower() for obj in objs])
    objs = idfVar.idfobjects['OutdoorAir:Mixer'.upper()]
    outVarNamesToDelete.extend([obj.Outdoor_Air_Stream_Node_Name.lower() for obj in objs])
    emsSensorNamesToDelete = []
    for emsSensor in emsSensors:
        if emsSensor.OutputVariable_or_OutputMeter_Index_Key_Name.lower() in outVarNamesToDelete:
            emsSensorNamesToDelete.append(emsSensor.Name)
    for sensName in emsSensorNamesToDelete:
        delObject(idfVar,'EnergyManagementSystem:Sensor',sensName)
    # EnergyManagementSystem:Actuator
    emsActs = idfVar.idfobjects['EnergyManagementSystem:Actuator'.upper()]
    objs = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    actNamesToDelete = [obj.Name.lower() for obj in objs]
    objs = idfVar.idfobjects['Fan:OnOff'.upper()]
    actNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['SetpointManager:MixedAir'.upper()]
    actNamesToDelete.extend([obj.Setpoint_Node_or_NodeList_Name.lower() for obj in objs])
    objs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    actNamesToDelete.extend([obj.Supply_Side_Outlet_Node_Names.lower() for obj in objs])
    objs = idfVar.idfobjects['Pump:ConstantSpeed'.upper()]
    actNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Chiller:Electric:ReformulatedEIR'.upper()]
    actNamesToDelete.extend([obj.Name.lower() for obj in objs])
    emsActuatorNamesToDelete = []
    for emsAct in emsActs:
        if emsAct.Actuated_Component_Unique_Name.lower() in actNamesToDelete:
            emsActuatorNamesToDelete.append(emsAct.Name)
    for actName in emsActuatorNamesToDelete:
        delObject(idfVar,'EnergyManagementSystem:Actuator',actName)
    # EnergyManagementSystem:InternalVariable
    emsIntVars = idfVar.idfobjects['EnergyManagementSystem:InternalVariable'.upper()]
    objs = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    intVarNamesToDelete = [obj.Name.lower() for obj in objs]
    objs = idfVar.idfobjects['Fan:OnOff'.upper()]
    intVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    intVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Pump:ConstantSpeed'.upper()]
    intVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    objs = idfVar.idfobjects['Controller:OutdoorAir'.upper()]
    intVarNamesToDelete.extend([obj.Name.lower() for obj in objs])
    emsIntVarNamesToDelete = []
    for emsIntVar in emsIntVars:
        if emsIntVar.Internal_Data_Index_Key_Name.lower() in intVarNamesToDelete:
            emsIntVarNamesToDelete.append(emsIntVar.Name)
    for intVarName in emsIntVarNamesToDelete:
        delObject(idfVar,'EnergyManagementSystem:InternalVariable',intVarName)
    # EnergyManagementSystem:OutputVariable
    emsOutVars = idfVar.idfobjects['EnergyManagementSystem:OutputVariable'.upper()]
    emsOutVarNamesToDelete = []
    for emsOutVar in emsOutVars:
        if 'c_sp' in emsOutVar.Name.lower():
            emsOutVarNamesToDelete.append(emsOutVar.Name)
    for outVarName in emsOutVarNamesToDelete:
        delObject(idfVar,'EnergyManagementSystem:OutputVariable',outVarName)



def modifySurfacesConsMat(idfVar):
    consIntSrcs = idfVar.idfobjects['Construction:InternalSource'.upper()]
    idfVar.newidfobject('Construction:InternalSource'.upper())
    consIntSrcs[-1].Name = 'qqradiant float floor'
    consIntSrcs[-1].Source_Present_After_Layer_Number = 2
    consIntSrcs[-1].Temperature_Calculation_Requested_After_Layer_Number = 1
    consIntSrcs[-1].Dimensions_for_the_CTF_Calculation = 1
    consIntSrcs[-1].Tube_Spacing = 0.20
    consIntSrcs[-1].Outside_Layer = 'qq100mm Normalweight concrete floor'
    consIntSrcs[-1].Layer_2 = 'qqFLOAT FLOOR INS - EXPANDED EXT POLYSTYRENE'
    consIntSrcs[-1].Layer_3 = 'qqScreed'
    idfVar.newidfobject('Construction:InternalSource'.upper())
    consIntSrcs[-1].Name = 'qqradiant float floor Reverse'
    consIntSrcs[-1].Source_Present_After_Layer_Number = 1
    consIntSrcs[-1].Temperature_Calculation_Requested_After_Layer_Number = 1
    consIntSrcs[-1].Dimensions_for_the_CTF_Calculation = 1
    consIntSrcs[-1].Tube_Spacing = 0.20
    consIntSrcs[-1].Outside_Layer = 'qqScreed'
    consIntSrcs[-1].Layer_2 = 'qqFLOAT FLOOR INS - EXPANDED EXT POLYSTYRENE'
    consIntSrcs[-1].Layer_3 = 'qq100mm Normalweight concrete floor'
    idfVar.newidfobject('Construction:InternalSource'.upper())
    consIntSrcs[-1].Name = 'qqradiant ground floor'
    consIntSrcs[-1].Source_Present_After_Layer_Number = 2
    consIntSrcs[-1].Temperature_Calculation_Requested_After_Layer_Number = 1
    consIntSrcs[-1].Dimensions_for_the_CTF_Calculation = 1
    consIntSrcs[-1].Tube_Spacing = 0.20
    consIntSrcs[-1].Outside_Layer = 'qq100mm Normalweight concrete floor'
    consIntSrcs[-1].Layer_2 = 'qqGROUND FLOOR INS - EXPANDED EXT POLYSTYRENE'
    consIntSrcs[-1].Layer_3 = 'qqScreed'
    # Now add the materials for each layer
    materials = idfVar.idfobjects['Material'.upper()]
    idfVar.newidfobject('Material'.upper())
    materials[-1].Name = 'qq100mm Normalweight concrete floor'
    materials[-1].Roughness = 'MediumRough'
    materials[-1].Thickness = 0.1016
    materials[-1].Conductivity = 2.31
    materials[-1].Density = 2322
    materials[-1].Specific_Heat = 832
    idfVar.newidfobject('Material'.upper())
    materials[-1].Name = 'qqFLOAT FLOOR INS - EXPANDED EXT POLYSTYRENE'
    materials[-1].Roughness = 'Rough'
    materials[-1].Thickness = 0.025
    materials[-1].Conductivity = 2.0000000E-02
    materials[-1].Density = 56.06000
    materials[-1].Specific_Heat = 1210.000
    materials[-1].Thermal_Absorptance = 0.9000000
    materials[-1].Solar_Absorptance = 0.5000000
    materials[-1].Visible_Absorptance = 0.5000000
    idfVar.newidfobject('Material'.upper())
    materials[-1].Name = 'qqGROUND FLOOR INS - EXPANDED EXT POLYSTYRENE'
    materials[-1].Roughness = 'Rough'
    materials[-1].Thickness = 0.038
    materials[-1].Conductivity = 2.0000000E-02
    materials[-1].Density = 56.06000
    materials[-1].Specific_Heat = 1210.000
    materials[-1].Thermal_Absorptance = 0.9000000
    materials[-1].Solar_Absorptance = 0.5000000
    materials[-1].Visible_Absorptance = 0.5000000
    idfVar.newidfobject('Material'.upper())
    materials[-1].Name = 'qqScreed'
    materials[-1].Roughness = 'Smooth'
    materials[-1].Thickness = 0.05
    materials[-1].Conductivity = 0.72
    materials[-1].Density = 1860
    materials[-1].Specific_Heat = 840
    materials[-1].Thermal_Absorptance = 0.9000000
    materials[-1].Solar_Absorptance = 0.5000000
    materials[-1].Visible_Absorptance = 0.5000000
    bldgSurfDets = idfVar.idfobjects['BuildingSurface:Detailed'.upper()]
    bldgSurfDetNames = [srf.Name for srf in bldgSurfDets]
    znLtRadVaris = idfVar.idfobjects['ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper()]
    sizZones = idfVar.idfobjects['Sizing:Zone'.upper()]
    sizeZoneNames = [sz.Zone_or_ZoneList_Name for sz in sizZones]
    grdFlrSurfCount = 0
    othrFlrSurfCount = 0
    for bldgSurfDet in bldgSurfDets:
        if bldgSurfDet.Surface_Type == 'Floor' and bldgSurfDet.Zone_Name in sizeZoneNames:
            if bldgSurfDet.Outside_Boundary_Condition == 'Ground':
                bldgSurfDet.Construction_Name = 'qqradiant ground floor'
                grdFlrSurfCount = grdFlrSurfCount + 1
            else:
                bldgSurfDet.Construction_Name = 'qqradiant float floor'
                othrFlrSurfCount = othrFlrSurfCount + 1
                if bldgSurfDet.Outside_Boundary_Condition_Object in bldgSurfDetNames:
                    for surf in bldgSurfDets:
                        if bldgSurfDet.Outside_Boundary_Condition_Object == surf.Name:
                            surf.Construction_Name = 'qqradiant float floor Reverse'
            idfVar.newidfobject('ZoneHVAC:LowTemperatureRadiant:VariableFlow'.upper())
            znLtRadVaris[-1].Name = bldgSurfDet.Name + '_znLtRadFloor'  # was bldgSurfDet.Zone_Name + '_znLtRadFloor'
            znLtRadVaris[-1].Availability_Schedule_Name = 'qqRadiantSysAvailSched'
            znLtRadVaris[-1].Zone_Name = bldgSurfDet.Zone_Name
            znLtRadVaris[-1].Surface_Name_or_Radiant_Surface_Group_Name = bldgSurfDet.Name
            znLtRadVaris[-1].Hydronic_Tubing_Inside_Diameter = 0.12
            znLtRadVaris[-1].Hydronic_Tubing_Length = 'autosize'
            znLtRadVaris[-1].Temperature_Control_Type = 'MeanAirTemperature'
            znLtRadVaris[-1].Heating_Design_Capacity_Method = 'HeatingDesignCapacity'
            znLtRadVaris[-1].Heating_Design_Capacity = 'autosize'
            znLtRadVaris[-1].Heating_Design_Capacity_Per_Floor_Area = ''
            znLtRadVaris[-1].Fraction_of_Autosized_Heating_Design_Capacity = 1.0
            znLtRadVaris[-1].Maximum_Hot_Water_Flow = 'autosize'
            znLtRadVaris[-1].Heating_Water_Inlet_Node_Name = bldgSurfDet.Name + ' Heating Water Inlet Node'
            znLtRadVaris[-1].Heating_Water_Outlet_Node_Name = bldgSurfDet.Name + ' Heating Water Outlet Node'
            znLtRadVaris[-1].Heating_Control_Throttling_Range = 2.0
            znLtRadVaris[-1].Heating_Control_Temperature_Schedule_Name = 'qqRadiantHeatingSetpoints'
            znLtRadVaris[-1].Cooling_Design_Capacity_Method = 'CoolingDesignCapacity'
            znLtRadVaris[-1].Cooling_Design_Capacity = 'autosize'
            znLtRadVaris[-1].Cooling_Design_Capacity_Per_Floor_Area = ''
            znLtRadVaris[-1].Fraction_of_Autosized_Cooling_Design_Capacity = 1.0
            znLtRadVaris[-1].Maximum_Cold_Water_Flow = 'autosize'
            znLtRadVaris[-1].Cooling_Water_Inlet_Node_Name = bldgSurfDet.Name + ' Cooling Water Inlet Node'
            znLtRadVaris[-1].Cooling_Water_Outlet_Node_Name = bldgSurfDet.Name + ' Cooling Water Outlet Node'
            znLtRadVaris[-1].Cooling_Control_Throttling_Range = 2.0
            znLtRadVaris[-1].Cooling_Control_Temperature_Schedule_Name = 'qqRadiantCoolingSetpoints'
            znLtRadVaris[-1].Cooling_Design_Capacity = 'autosize'
            znLtRadVaris[-1].Condensation_Control_Type = 'SimpleOff'
            znLtRadVaris[-1].Condensation_Control_Dewpoint_Offset = 1.0
            znLtRadVaris[-1].Number_of_Circuits = 'OnePerSurface'
            znLtRadVaris[-1].Circuit_Length = '106.7'


    #print "Number of ground floor surfaces and other floor surfaces: ", grdFlrSurfCount,othrFlrSurfCount

    schdCmpcts = idfVar.idfobjects['Schedule:Compact'.upper()]
    #heating schedule
    sRadTempHeat = idfVar.newidfobject('Schedule:Compact'.upper())
    sRadTempHeat.Name = 'qqRadiantHeatingSetpoints'
    sRadTempHeat.Schedule_Type_Limits_Name = 'TEMPERATURE'
    sRadTempHeat.Field_1 = 'Through: 12/31'
    sRadTempHeat.Field_2 = 'For: Weekdays WinterDesignDay'
    sRadTempHeat.Field_3 = 'Until: 05:00'
    sRadTempHeat.Field_4 = 18.3
    sRadTempHeat.Field_5 = 'Until: 06:00'
    sRadTempHeat.Field_6 = 18.6
    sRadTempHeat.Field_7 = 'Until: 07:00'
    sRadTempHeat.Field_8 = 18.8
    sRadTempHeat.Field_9 = 'Until: 22:00'
    sRadTempHeat.Field_10 = 18.8
    sRadTempHeat.Field_11 = 'Until: 24:00'
    sRadTempHeat.Field_12 = 18.3
    sRadTempHeat.Field_13 = 'For SummerDesignDay'
    sRadTempHeat.Field_14 = 'Until: 24:00'
    sRadTempHeat.Field_15 = 18.3
    sRadTempHeat.Field_16 = 'For: Saturday'
    sRadTempHeat.Field_17 = 'Until: 05:00'
    sRadTempHeat.Field_18 = 18.3
    sRadTempHeat.Field_19 = 'Until: 06:00'
    sRadTempHeat.Field_20 = 18.6
    sRadTempHeat.Field_21 = 'Until: 07:00'
    sRadTempHeat.Field_22 = 18.8
    sRadTempHeat.Field_23 = 'Until: 17:00'
    sRadTempHeat.Field_24 = 18.8
    sRadTempHeat.Field_25 = 'Until: 24:00'
    sRadTempHeat.Field_26 = 18.3
    sRadTempHeat.Field_27 = 'For: Sunday Holidays AllOtherDays'
    sRadTempHeat.Field_28 = 'Until: 24:00'
    sRadTempHeat.Field_29 = 18.3
    #cooling schedule
    sRadTempCool = idfVar.newidfobject('Schedule:Compact'.upper())
    sRadTempCool.Name = 'qqRadiantCoolingSetpoints'
    sRadTempCool.Schedule_Type_Limits_Name = 'TEMPERATURE'
    sRadTempCool.Field_1 = 'Through: 12/31'
    sRadTempCool.Field_2 = 'For: Weekdays SummerDesignDay'
    sRadTempCool.Field_3 = 'Until: 05:00'
    sRadTempCool.Field_4 = 26.7
    sRadTempCool.Field_5 = 'Until: 06:00'
    sRadTempCool.Field_6 = 25.7
    sRadTempCool.Field_7 = 'Until: 07:00'
    sRadTempCool.Field_8 = 25.0
    sRadTempCool.Field_9 = 'Until: 22:00'
    sRadTempCool.Field_10 = 24.0
    sRadTempCool.Field_11 = 'Until: 24:00'
    sRadTempCool.Field_12 = 26.7
    sRadTempCool.Field_13 = 'For WinterDesignDay'
    sRadTempCool.Field_14 = 'Until: 24:00'
    sRadTempCool.Field_15 = 26.7
    sRadTempCool.Field_16 = 'For: Saturday'
    sRadTempCool.Field_17 = 'Until: 05:00'
    sRadTempCool.Field_18 = 26.7
    sRadTempCool.Field_19 = 'Until: 06:00'
    sRadTempCool.Field_20 = 25.7
    sRadTempCool.Field_21 = 'Until: 07:00'
    sRadTempCool.Field_22 = 25.0
    sRadTempCool.Field_23 = 'Until: 17:00'
    sRadTempCool.Field_24 = 24.0
    sRadTempCool.Field_25 = 'Until: 24:00'
    sRadTempCool.Field_26 = 26.7
    sRadTempCool.Field_27 = 'For: Sunday Holidays AllOtherDays'
    sRadTempCool.Field_28 = 'Until: 24:00'
    sRadTempCool.Field_29 = 26.7
    #availability schedule
    sRadTempAvail = idfVar.newidfobject('Schedule:Compact'.upper())
    sRadTempAvail.Name = 'qqRadiantSysAvailSched'
    sRadTempAvail.Schedule_Type_Limits_Name = 'FRACTION'
    sRadTempAvail.Field_1 = 'Through: 12/31'
    sRadTempAvail.Field_2 = 'For: Alldays'
    sRadTempAvail.Field_3 = 'Until: 24:00'
    sRadTempAvail.Field_4 = 1.00


def measHS57_VRF(oldFileName, newFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    appendMeasureToBuildingName(theIdf,'HS57','')
    adjustTransformerCapacity(theIdf,oldFileName)
    convertToSimpleWaterHeaters(theIdf)
    zoneToSys = associateZoneWithSysOrPTAC(theIdf)
    zoneToRetainedObjNames = retainSpecObjNames(theIdf,zoneToSys)
    deleteEMSforHVAC(theIdf)
    deleteHVAC(theIdf, 'HS57_VRF')
    addVariableRefrigerantFlow(theIdf,zoneToRetainedObjNames)
    fixZeroBranches(theIdf)
    fixRefrigRackAirInletNode(theIdf)
    theIdf.saveas(newFileName)

def associateZoneWithSysOrPTAC(idfVar):
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    zones = idfVar.idfobjects["Zone".upper()]
    equipConns = idfVar.idfobjects["ZoneHVAC:EquipmentConnections".upper()]
    retPlens = idfVar.idfobjects["AirLoopHVAC:ReturnPlenum".upper()]
    zoneMixers = idfVar.idfobjects["AirLoopHVAC:ZoneMixer".upper()]
    zoneToSys = {}
    for zone in zones:
        print "Zone.Name: ",zone.Name
        for equipConn in equipConns:
            if zone.Name.lower() == equipConn.Zone_Name.lower():
                print " ZoneHVAC:EquipmentConnections.Zone_Return_Air_Node_Name: ", equipConn.Zone_Return_Air_Node_Name
                mixPlenOutlet = equipConn.Zone_Return_Air_Node_Name
                for retPlen in retPlens:
                    for retPlenFieldName in retPlen.fieldnames:
                        if retPlen[retPlenFieldName] and 'Inlet' in retPlenFieldName:
                            if equipConn.Zone_Return_Air_Node_Name == retPlen[retPlenFieldName]:
                                print "  AirLoopHVAC:ReturnPlenum.Outlet_Node_Name: ", retPlen.Outlet_Node_Name
                                mixPlenOutlet = retPlen.Outlet_Node_Name
                for zoneMixer in zoneMixers:
                    for zoneMixerFieldName in zoneMixer.fieldnames:
                        if zoneMixer[zoneMixerFieldName] and 'Inlet' in zoneMixerFieldName:
                            if mixPlenOutlet == zoneMixer[zoneMixerFieldName]:
                                print "   AirLoopHVAC:ZoneMixer.Outlet_Node_Name: ", zoneMixer.Outlet_Node_Name
                                for airLoopHVAC in airLoopHVACs:
                                    if airLoopHVAC.Demand_Side_Outlet_Node_Name == zoneMixer.Outlet_Node_Name:
                                        print "    AirLoopHVAC.Name: ",airLoopHVAC.Name
                                        zoneToSys[zone.Name] = [airLoopHVAC.Name,'AirLoopHVAC']
    PTACs = idfVar.idfobjects["ZoneHVAC:PackagedTerminalAirConditioner".upper()]
    zoneEquipLists = idfVar.idfobjects["ZoneHVAC:EquipmentList".upper()]
    for PTAC in PTACs:
        for zoneEquipList in zoneEquipLists:
            if PTAC.Name == zoneEquipList.Zone_Equipment_2_Name:
                for equipConn in equipConns:
                    if equipConn.Zone_Conditioning_Equipment_List_Name == zoneEquipList.Name:
                        zoneToSys[equipConn.Zone_Name] = [PTAC.Name,'PTAC']
            elif PTAC.Name == zoneEquipList.Zone_Equipment_1_Name:
                for equipConn in equipConns:
                    if equipConn.Zone_Conditioning_Equipment_List_Name == zoneEquipList.Name:
                        zoneToSys[equipConn.Zone_Name] = [PTAC.Name,'PTAC']
    UnitHtrs = idfVar.idfobjects["ZoneHVAC:UnitHeater".upper()]
    zoneEquipLists = idfVar.idfobjects["ZoneHVAC:EquipmentList".upper()]
    for UnitHtr in UnitHtrs:
        for zoneEquipList in zoneEquipLists:
            if UnitHtr.Name == zoneEquipList.Zone_Equipment_2_Name:
                for equipConn in equipConns:
                    if equipConn.Zone_Conditioning_Equipment_List_Name == zoneEquipList.Name:
                        zoneToSys[equipConn.Zone_Name] = [UnitHtr.Name,'UnitHtr']
            elif UnitHtr.Name == zoneEquipList.Zone_Equipment_1_Name:
                for equipConn in equipConns:
                    if equipConn.Zone_Conditioning_Equipment_List_Name == zoneEquipList.Name:
                        zoneToSys[equipConn.Zone_Name] = [UnitHtr.Name,'UnitHtr']
    print "zoneToSys: ", zoneToSys
    return zoneToSys

def retainSpecObjNames(idfVar,zoneToSys):
    znCtrlThStats = idfVar.idfobjects['ZoneControl:Thermostat'.upper()]
    statDualStPts = idfVar.idfobjects['ThermostatSetpoint:DualSetpoint'.upper()]
    statDualStPtNms = [stat.Name for stat in statDualStPts]
    statSnglStPts = idfVar.idfobjects['ThermostatSetpoint:SingleHeating'.upper()]
    statSnglStPtNms = [stat.Name for stat in statSnglStPts]
    alUnitHpW2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper()]
    alUnitHpW2Anms = [u.Name for u in alUnitHpW2As]
    alUnitFurnHCs = idfVar.idfobjects['AirLoopHVAC:Unitary:Furnace:HeatCool'.upper()]
    alUnitFurnHCnms = [u.Name for u in alUnitFurnHCs]
    alUnitHCs = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatCool'.upper()]
    alUnitHCnms = [u.Name for u in alUnitHCs]
    alUnitHpA2As = idfVar.idfobjects['AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper()]
    alUnitHpA2Anms = [u.Name for u in alUnitHpA2As]
    alUnitUntSyss = idfVar.idfobjects['AirLoopHVAC:UnitarySystem'.upper()]
    alUnitUntSysnms = [u.Name for u in alUnitUntSyss]
    fanVarVols = idfVar.idfobjects['Fan:VariableVolume'.upper()]
    fanVarVolNms = [u.Name for u in fanVarVols]
    fanConstVols = idfVar.idfobjects['Fan:ConstantVolume'.upper()]
    fanConstVolNms = [u.Name for u in fanConstVols]
    zoneSizings = idfVar.idfobjects['Sizing:Zone'.upper()]
    retainedObjNames = {}
##    print "zoneToSys: ", zoneToSys
    for zn in zoneToSys:
        # get the thermostat schedules
        retSysName,retSysType = zoneToSys[zn]
        retHtStPtSch = ''
        retClStPtSch = ''
        for znCtrlThStat in znCtrlThStats:
            if znCtrlThStat.Zone_or_ZoneList_Name.lower() == zn.lower():
                flds = znCtrlThStat.fieldnames
                for fld  in flds:
                    if znCtrlThStat[fld] and 'Control' in fld and '_Name' in fld and 'Schedule' not in fld and 'Zone' not in fld:
                        curCtrlName = znCtrlThStat[fld]
                        if curCtrlName in statDualStPtNms:
                            curDualStPt = idfVar.getobject('ThermostatSetpoint:DualSetpoint'.upper(),curCtrlName)
                            retHtStPtSch = curDualStPt.Heating_Setpoint_Temperature_Schedule_Name
                            retClStPtSch = curDualStPt.Cooling_Setpoint_Temperature_Schedule_Name
                        elif curCtrlName in statSnglStPtNms:
                            curSnglStPt = idfVar.getobject('ThermostatSetpoint:SingleHeating'.upper(),curCtrlName)
                            retHtStPtSch = curSnglStPt.Setpoint_Temperature_Schedule_Name
                            retClStPtSch = 'none'
        # get the fan availability schedule
        if retSysType == 'AirLoopHVAC':
            curAirLpHvac = idfVar.getobject('AirLoopHVAC'.upper(),retSysName)
            curBrnchLst = idfVar.getobject('BranchList'.upper(),curAirLpHvac.Branch_List_Name)
            curMainBrnch = idfVar.getobject('Branch'.upper(),curBrnchLst.Branch_1_Name)
            flds = curMainBrnch.fieldnames
            for fld  in flds:
                if curMainBrnch[fld] and 'Component' in fld and '_Name' in fld and 'Inlet' not in fld and 'Outlet' not in fld:
                    if curMainBrnch[fld] in alUnitHpW2Anms:
                        curUnitObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper(),curMainBrnch[fld])
                        curFanObj = idfVar.getobject(curUnitObj.Supply_Air_Fan_Object_Type.upper(),curUnitObj.Supply_Air_Fan_Name)
                    elif curMainBrnch[fld] in alUnitFurnHCnms:
                        curUnitObj = idfVar.getobject('AirLoopHVAC:Unitary:Furnace:HeatCool'.upper(),curMainBrnch[fld])
                        curFanObj = idfVar.getobject(curUnitObj.Supply_Fan_Object_Type.upper(),curUnitObj.Supply_Fan_Name)
                    elif curMainBrnch[fld] in alUnitHCnms:
                        curUnitObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatCool'.upper(),curMainBrnch[fld])
                        curFanObj = idfVar.getobject(curUnitObj.Supply_Fan_Object_Type.upper(),curUnitObj.Supply_Fan_Name)
                    elif curMainBrnch[fld] in alUnitHpA2Anms:
                        curUnitObj = idfVar.getobject('AirLoopHVAC:UnitaryHeatPump:AirToAir'.upper(),curMainBrnch[fld])
                        curFanObj = idfVar.getobject(curUnitObj.Supply_Air_Fan_Object_Type.upper(),curUnitObj.Supply_Air_Fan_Name)
                    elif curMainBrnch[fld] in alUnitUntSysnms:
                        curUnitObj = idfVar.getobject('AirLoopHVAC:UnitarySystem'.upper(),curMainBrnch[fld])
                        curFanObj = idfVar.getobject(curUnitObj.Supply_Fan_Object_Type.upper(),curUnitObj.Supply_Fan_Name)
                    elif curMainBrnch[fld] in fanVarVolNms:
                        curFanObj = idfVar.getobject('Fan:VariableVolume'.upper(),curMainBrnch[fld])
                    elif curMainBrnch[fld] in fanConstVolNms:
                        curFanObj = idfVar.getobject('Fan:ConstantVolume'.upper(),curMainBrnch[fld])
        elif retSysType == 'PTAC':
            curUnitObj = idfVar.getobject('ZoneHVAC:PackagedTerminalAirConditioner'.upper(),retSysName)
            curFanObj = idfVar.getobject(curUnitObj.Supply_Air_Fan_Object_Type.upper(),curUnitObj.Supply_Air_Fan_Name)
        elif retSysType == 'UnitHtr':
            curUnitObj = idfVar.getobject('ZoneHVAC:UnitHeater'.upper(),retSysName)
            curFanObj = idfVar.getobject(curUnitObj.Supply_Air_Fan_Object_Type.upper(),curUnitObj.Supply_Air_Fan_Name)
        else:
            print "ERROR: retSysType not recognized: ", retSysType
        curFanAvailSch = curFanObj.Availability_Schedule_Name
        #get the DesignSpecification:OutdoorAir name
        for zoneSizing in zoneSizings:
            if zoneSizing.Zone_or_ZoneList_Name.lower() == zn.lower():
                if zoneSizing.Design_Specification_Outdoor_Air_Object_Name:
                    curDSOA = idfVar.getobject('DesignSpecification:OutdoorAir'.upper(),zoneSizing.Design_Specification_Outdoor_Air_Object_Name)
                    retDSOAmethod = curDSOA.Outdoor_Air_Method.lower()
                    if retDSOAmethod == 'flow/area':
                        retDSOAvalPerArea = curDSOA.Outdoor_Air_Flow_per_Zone_Floor_Area
                        retDSOAvalPerPers = 0
                        retDSOAvalPerZone = 0
                    elif retDSOAmethod == 'flow/person':
                        retDSOAvalPerArea = 0
                        retDSOAvalPerPers = curDSOA.Outdoor_Air_Flow_per_Person
                        retDSOAvalPerZone = 0
                    elif retDSOAmethod == 'flow/zone':
                        retDSOAvalPerArea = 0
                        retDSOAvalPerPers = 0
                        retDSOAvalPerZone = curDSOA.Outdoor_Air_Flow_per_Zone
                    elif retDSOAmethod == 'sum':
                        retDSOAvalPerArea = curDSOA.Outdoor_Air_Flow_per_Zone_Floor_Area
                        retDSOAvalPerPers = curDSOA.Outdoor_Air_Flow_per_Person
                        retDSOAvalPerZone = curDSOA.Outdoor_Air_Flow_per_Zone
                break
        retainedObjNames[zn] = [retSysType,retSysName,retClStPtSch,retHtStPtSch,curFanAvailSch,retDSOAmethod,retDSOAvalPerArea,retDSOAvalPerPers,retDSOAvalPerZone]
##    print "retainedObjNames: ", retainedObjNames
    return retainedObjNames

def addVariableRefrigerantFlow(idfVar,zoneToRetObjNms):
    hvacZnVRFs = idfVar.idfobjects['HVACTemplate:Zone:VRF'.upper()]
    hvacSysVRFs = idfVar.idfobjects['HVACTemplate:System:VRF'.upper()]
    hvacStats = idfVar.idfobjects['HVACTemplate:Thermostat'.upper()]
    addCoolStPtForLittleCooling = False
    #first step is to put the zones into groups of 20
    #if the system already has 2 to 20 zones, just leave alone
    #if the system has more than 20 zones, break it into groups of 20
    #if the system has one zone, combine it into groups of 20
    origSysToZne = {}
    revSysToZne = {}
    for zn in zoneToRetObjNms:
        retSysType,retSysName,retClStPtSch,retHtStPtSch,curFanAvailSch,retDSOAmethod,retDSOAvalPerArea,retDSOAvalPerPers,retDSOAvalPerZone = zoneToRetObjNms[zn]
        if retSysName in origSysToZne:
            origSysToZne[retSysName].append(zn)
        else:
            origSysToZne[retSysName] = [zn,]
    createdSysCount = 0
    for sys in origSysToZne:
        lenL = len(origSysToZne[sys])
        origList = origSysToZne[sys]
        if lenL > 20:
            for i in range(0,lenL,20):
                revSysToZne[sys+str(i)] = origList[i:i+20]
        elif lenL >= 2:
            revSysToZne[sys] = origList # just copy the original list
        elif lenL == 1:
            curCreatedName = 'createdSys_' + str(createdSysCount)
            zn = origSysToZne[sys][0]
            if curCreatedName in revSysToZne:
                if len(revSysToZne[curCreatedName]) >= 20:
                    createdSysCount += 1
                    revSysToZne['createdSys_' + str(createdSysCount)] = [zn,]
                else:
                    revSysToZne[curCreatedName].append(zn)
            else:
                revSysToZne[curCreatedName] = [zn,]
        else:
            print "ERROR: Undefined original length: ", sys
    for sys in revSysToZne:
        lstOfZones = revSysToZne[sys]
        # HVACTemplate:System:VRF
        # values taken from HVACTemplate-5ZoneVRF.idf
        idfVar.newidfobject('HVACTemplate:System:VRF'.upper())
        hvacSysVRFs[-1].Name = sys
        hvacSysVRFs[-1].System_Availability_Schedule_Name = ''
        hvacSysVRFs[-1].Gross_Rated_Total_Cooling_Capacity = 'autosize'
        hvacSysVRFs[-1].Gross_Rated_Cooling_COP = 4.90
        hvacSysVRFs[-1].Minimum_Outdoor_Temperature_in_Cooling_Mode = -6
        hvacSysVRFs[-1].Maximum_Outdoor_Temperature_in_Cooling_Mode = 43
        hvacSysVRFs[-1].Gross_Rated_Heating_Capacity = 'autosize'
        hvacSysVRFs[-1].Rated_Heating_Capacity_Sizing_Ratio = 1
        hvacSysVRFs[-1].Gross_Rated_Heating_COP = 4.80
        hvacSysVRFs[-1].Minimum_Outdoor_Temperature_in_Heating_Mode = -25
        hvacSysVRFs[-1].Maximum_Outdoor_Temperature_in_Heating_Mode = 25
        hvacSysVRFs[-1].Minimum_Heat_Pump_PartLoad_Ratio = 0.15
        hvacSysVRFs[-1].Zone_Name_for_Master_Thermostat_Location = lstOfZones[0] #just pick the first zone in list
        hvacSysVRFs[-1].Master_Thermostat_Priority_Control_Type = 'LoadPriority'
        hvacSysVRFs[-1].Thermostat_Priority_Schedule_Name = ''
        hvacSysVRFs[-1].Heat_Pump_Waste_Heat_Recovery = 'Yes'
        hvacSysVRFs[-1].Equivalent_Piping_Length_used_for_Piping_Correction_Factor_in_Cooling_Mode = 30
        hvacSysVRFs[-1].Vertical_Height_used_for_Piping_Correction_Factor = 10
        hvacSysVRFs[-1].Equivalent_Piping_Length_used_for_Piping_Correction_Factor_in_Heating_Mode = 30
        hvacSysVRFs[-1].Crankcase_Heater_Power_per_Compressor = 20
        hvacSysVRFs[-1].Number_of_Compressors = 2
        hvacSysVRFs[-1].Ratio_of_Compressor_Size_to_Total_Compressor_Capacity = 0.5
        hvacSysVRFs[-1].Maximum_Outdoor_Drybulb_Temperature_for_Crankcase_Heater = 5
        hvacSysVRFs[-1].Defrost_Strategy = 'Resistive'
        hvacSysVRFs[-1].Defrost_Control = 'Timed'
        hvacSysVRFs[-1].Defrost_Time_Period_Fraction = 0.058333
        hvacSysVRFs[-1].Resistive_Defrost_Heater_Capacity = 'autosize'
        hvacSysVRFs[-1].Maximum_Outdoor_Drybulb_Temperature_for_Defrost_Operation = 5
        hvacSysVRFs[-1].Condenser_Type = 'AirCooled'
        hvacSysVRFs[-1].Water_Condenser_Volume_Flow_Rate = 'autosize'
        hvacSysVRFs[-1].Evaporative_Condenser_Effectiveness = 0.9
        hvacSysVRFs[-1].Evaporative_Condenser_Air_Flow_Rate = 'autosize'
        hvacSysVRFs[-1].Evaporative_Condenser_Pump_Rated_Power_Consumption = ''
        hvacSysVRFs[-1].Basin_Heater_Capacity = ''
        hvacSysVRFs[-1].Basin_Heater_Setpoint_Temperature = 2
        hvacSysVRFs[-1].Basin_Heater_Operating_Schedule_Name = ''
        hvacSysVRFs[-1].Fuel_Type = 'Electricity'
        hvacSysVRFs[-1].Minimum_Outdoor_Temperature_in_Heat_Recovery_Mode = -15
        hvacSysVRFs[-1].Maximum_Outdoor_Temperature_in_Heat_Recovery_Mode = 45
        for zn in lstOfZones:
            retSysType,retSysName,retClStPtSch,retHtStPtSch,curFanAvailSch,retDSOAmethod,retDSOAvalPerArea,retDSOAvalPerPers,retDSOAvalPerZone = zoneToRetObjNms[zn]
            # HVACTemplate:Thermostat
            idfVar.newidfobject('HVACTemplate:Thermostat'.upper())
            hvacStats[-1].Name = zn + '_stat'
            hvacStats[-1].Heating_Setpoint_Schedule_Name = retHtStPtSch
            hvacStats[-1].Constant_Heating_Setpoint = ''
            if retClStPtSch != 'none':
                hvacStats[-1].Cooling_Setpoint_Schedule_Name = retClStPtSch
            else:
                hvacStats[-1].Cooling_Setpoint_Schedule_Name = 'qqCoolStPtSchForLittleCooling'
                addCoolStPtForLittleCooling = True
            hvacStats[-1].Constant_Cooling_Setpoint = ''
            # HVACTemplate:Zone:VRF
            idfVar.newidfobject('HVACTemplate:Zone:VRF'.upper())
            hvacZnVRFs[-1].Zone_Name = zn
            hvacZnVRFs[-1].Template_VRF_System_Name = sys
            hvacZnVRFs[-1].Template_Thermostat_Name = hvacStats[-1].Name
            hvacZnVRFs[-1].Zone_Heating_Sizing_Factor = ''
            hvacZnVRFs[-1].Zone_Cooling_Sizing_Factor = ''
            hvacZnVRFs[-1].Rated_Total_Heating_Capacity_Sizing_Ratio = 'autosize'
            hvacZnVRFs[-1].Cooling_Supply_Air_Flow_Rate = 'autosize'
            hvacZnVRFs[-1].No_Cooling_Supply_Air_Flow_Rate = 'autosize'
            if retClStPtSch != 'none' and zn !='MechanicalRoomFlr1' :
                hvacZnVRFs[-1].Heating_Supply_Air_Flow_Rate = 'autosize'
            else:  #should only happen in HotelSmall for MechanicalRoomFlr1
                hvacZnVRFs[-1].Heating_Supply_Air_Flow_Rate = 0.001
            hvacZnVRFs[-1].No_Heating_Supply_Air_Flow_Rate = 'autosize'
            hvacZnVRFs[-1].Cooling_Outdoor_Air_Flow_Rate = 'autosize'
            hvacZnVRFs[-1].Heating_Outdoor_Air_Flow_Rate = 'autosize'
            hvacZnVRFs[-1].No_Load_Outdoor_Air_Flow_Rate = 'autosize'
            hvacZnVRFs[-1].Outdoor_Air_Method = retDSOAmethod
            if retDSOAmethod == 'flow/area':
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Person = ''
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone_Floor_Area = retDSOAvalPerArea
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone = ''
            elif retDSOAmethod == 'flow/person':
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Person = retDSOAvalPerPers
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone_Floor_Area = ''
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone = ''
            elif retDSOAmethod == 'flow/zone':
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Person = ''
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone_Floor_Area = ''
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone = retDSOAvalPerZone
            elif retDSOAmethod == 'sum':
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Person = retDSOAvalPerPers
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone_Floor_Area = retDSOAvalPerArea
                hvacZnVRFs[-1].Outdoor_Air_Flow_Rate_per_Zone = retDSOAvalPerZone
            hvacZnVRFs[-1].Design_Specification_Outdoor_Air_Object_Name = ''
            hvacZnVRFs[-1].Design_Specification_Zone_Air_Distribution_Object_Name = ''
            hvacZnVRFs[-1].System_Availability_Schedule_Name = ''
            hvacZnVRFs[-1].Supply_Fan_Operating_Mode_Schedule_Name = curFanAvailSch
            hvacZnVRFs[-1].Supply_Air_Fan_placement = 'BlowThrough'
            hvacZnVRFs[-1].Supply_Fan_Total_Efficiency = 0.7
            hvacZnVRFs[-1].Supply_Fan_Delta_Pressure = 374 # 1.5" assuming outdoor air ducting - was 75
            hvacZnVRFs[-1].Supply_Fan_Motor_Efficiency = 0.9
            if retClStPtSch != 'none':
                hvacZnVRFs[-1].Cooling_Coil_Type = 'VariableRefrigerantFlowDX'
                hvacZnVRFs[-1].Cooling_Coil_Gross_Rated_Total_Capacity = 'autosize'
                hvacZnVRFs[-1].Cooling_Coil_Gross_Rated_Sensible_Heat_Ratio = 'autosize'
            else:
                hvacZnVRFs[-1].Cooling_Coil_Type = 'None'
                hvacZnVRFs[-1].Cooling_Coil_Gross_Rated_Total_Capacity = ''
                hvacZnVRFs[-1].Cooling_Coil_Gross_Rated_Sensible_Heat_Ratio = ''
            hvacZnVRFs[-1].Cooling_Coil_Availability_Schedule_Name = ''
            hvacZnVRFs[-1].Heat_Pump_Heating_Coil_Type = 'VariableRefrigerantFlowDX'
            hvacZnVRFs[-1].Heat_Pump_Heating_Coil_Availability_Schedule_Name = ''
            hvacZnVRFs[-1].Heat_Pump_Heating_Coil_Gross_Rated_Capacity = 'autosize'
            hvacZnVRFs[-1].Zone_Terminal_Unit_On_Parasitic_Electric_Energy_Use = ''
            hvacZnVRFs[-1].Zone_Terminal_Unit_Off_Parasitic_Electric_Energy_Use = ''
            hvacZnVRFs[-1].Dedicated_Outdoor_Air_System_Name = ''
            hvacZnVRFs[-1].Zone_Cooling_Design_Supply_Air_Temperature_Input_Method = 'SupplyAirTemperature'
            hvacZnVRFs[-1].Zone_Cooling_Design_Supply_Air_Temperature = 14
            hvacZnVRFs[-1].Zone_Cooling_Design_Supply_Air_Temperature_Difference = 11.11
            hvacZnVRFs[-1].Zone_Heating_Design_Supply_Air_Temperature_Input_Method = 'SupplyAirTemperature'
            hvacZnVRFs[-1].Zone_Heating_Design_Supply_Air_Temperature = 50
            hvacZnVRFs[-1].Zone_Heating_Design_Supply_Air_Temperature_Difference = 30
            hvacZnVRFs[-1].Baseboard_Heating_Type = 'None'
            hvacZnVRFs[-1].Baseboard_Heating_Availability_Schedule_Name = ''
            hvacZnVRFs[-1].Baseboard_Heating_Capacity = 'autosize'
    if addCoolStPtForLittleCooling:
        alwaysOneSchObj = idfVar.newidfobject("Schedule:Compact".upper())
        alwaysOneSchObj.Name = "qqCoolStPtSchForLittleCooling"
        alwaysOneSchObj.Schedule_Type_Limits_Name = "Any Number"
        alwaysOneSchObj.Field_1 = "Through: 12/31"
        alwaysOneSchObj.Field_2 = "For: AllDays"
        alwaysOneSchObj.Field_3 = "Until: 24:00"
        alwaysOneSchObj.Field_4 = "32.2" # 90F
    return

# ==================================================== END OF MEASURES =========================

# ==================================================== BEGINNING OF BASELINES =========================

def createSpecificBaseline(oldFileName, newFileName, bldgCode, cityCode, baselineCode):
    print "baselineCode: ",baselineCode
    print "--oldFileName:",oldFileName
    print "--newFileName:",newFileName
    if baselineCode == 'orig':
        baseOrig(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'FixDSOA':
        baseFixDSOA(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'FixOPHCJntrVAV':
        baseFixOPHCJntrVAV(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'FixAptHiCycle':
        baseFixAptHiCycle(oldFileName, newFileName, bldgCode, cityCode)
##    elif baselineCode == 'DelExistEMS':
##        baseDelExistEMS(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'AutoAll':
        baseAutoAll(oldFileName, newFileName, bldgCode, cityCode)
# moved PoorEzHt to be part of HC11_VAV since that is just one option in the VENT group of measures
# so the baseline was only being corrected by one of the possible three measures.
#    elif baselineCode == 'PoorEzHt':
#        basePoorEzHt(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'PrivOffc':
        basePrivOffc(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'RandOcc':
        baseRandOcc(oldFileName, newFileName, bldgCode, cityCode)
    elif baselineCode == 'Trnsfrmr':
        baseTrnsfrmr(oldFileName, newFileName, bldgCode, cityCode)

def baseOrig(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    ##obj = theIdf.newidfobject('EvaporativeCooler:Indirect:ResearchSpecial'.upper())
    ##printFieldNames(obj)
##    emsPrgs = theIdf.idfobjects["EnergyManagementSystem:Program".upper()]
##    for emsPrg in emsPrgs:
##        if 'econo' in emsPrg.Name.lower():
##            print emsPrg.Name

    if useQuickSim:
        changeToQuickSim(theIdf)
    addReportingObjects(theIdf)
    addMeteringObjects(theIdf)
    removePreprocessorMessage(theIdf)
    theIdf.saveas(newFileName)
    addWindowLibraryToFile(newFileName)
    # open and resave the file after including the window library
    theIdf2 = IDF(newFileName)
    theIdf2.saveas(newFileName)

def addReportingObjects(idfVar):
    outTabSums = idfVar.idfobjects["Output:Table:SummaryReports".upper()]
    outTabSums[:] =[]
    newOutTabSum = idfVar.newidfobject('Output:Table:SummaryReports'.upper())
    #newOutTabSum.Report_1_Name = "AllSummaryMonthlyAndSizingPeriod"
    newOutTabSum.Report_1_Name = "AllSummaryAndMonthly"  #shorten run time by getting rid of ZoneComponentLoadSummary report
    outTabStyle = idfVar.idfobjects["OutputControl:Table:Style".upper()][0]
    outTabStyle.Column_Separator = "XMLandHTML"
    outTabStyle.Unit_Conversion = "InchPound"

def addMeteringObjects(idfVar):
    #if Wired_INT_EQUIP meter does not exist, add it using just InteriorEquipment:Electricity
    mtrCustDecs = idfVar.idfobjects["Meter:CustomDecrement".upper()]
    found = False
    for mtrCustDec in mtrCustDecs:
        if mtrCustDec.Name.lower() == 'Wired_Int_EQUIP'.lower():
            found = True
    if not found:
    # add a special meter which is just plug loads that matched the name 'Wired_Int_EQUIP'
        spmeter2 = idfVar.newidfobject("Meter:Custom".upper())
        spmeter2.Name = "Wired_Int_EQUIP"
        spmeter2.Fuel_Type = "Electricity"
        spmeter2.Output_Variable_or_Meter_Name_1 = "InteriorEquipment:Electricity"
    outTabMonDem = idfVar.newidfobject("Output:Table:Monthly".upper())
    outTabMonDem.Name = "ElecDemandWiredIntEquip"
    outTabMonDem.Digits_After_Decimal = 3
    outTabMonDem.Variable_or_Meter_1_Name = "Wired_Int_EQUIP"
    outTabMonDem.Aggregation_Type_for_Variable_or_Meter_1 = "Maximum"
    outTabMonDem.Variable_or_Meter_2_Name = "Electricity:Facility"
    outTabMonDem.Aggregation_Type_for_Variable_or_Meter_2 = "ValueWhenMaximumOrMinimum"
    outTabMonDem.Variable_or_Meter_3_Name = "InteriorLights:Electricity"
    outTabMonDem.Aggregation_Type_for_Variable_or_Meter_3 = "ValueWhenMaximumOrMinimum"
    # Add a Peak Electrical Demand monthly report if it is not included already.
    # Only the apartment high rise did not have this report already
    outTabs = idfVar.idfobjects['Output:Table:Monthly'.upper()]
    found = False
    for outTab in outTabs:
        if outTab.Name == 'Peak Electrical Demand':
            found = True
    if not found:
        peakElecDemOutTabMon = idfVar.newidfobject("Output:Table:Monthly".upper())
        peakElecDemOutTabMon.Name = "Peak Electrical Demand"
        peakElecDemOutTabMon.Digits_After_Decimal = 3
        peakElecDemOutTabMon.Variable_or_Meter_1_Name = "Electricity:Facility"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_1 = "SumOrAverage"
        peakElecDemOutTabMon.Variable_or_Meter_2_Name = "Electricity:Facility"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_2 = "Maximum"
        peakElecDemOutTabMon.Variable_or_Meter_3_Name = "InteriorLights:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_3 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_4_Name = "InteriorEquipment:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_4 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_5_Name = "Fans:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_5 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_6_Name = "Heating:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_6 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_7_Name = "Cooling:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_7 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_8_Name = "ExteriorLights:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_8 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_9_Name = "Pumps:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_9 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_10_Name = "HeatRejection:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_10 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_11_Name = "ExteriorEquipment:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_11 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_12_Name = "Humidification:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_12 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_13_Name = "HeatRecovery:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_13 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_14_Name = "WaterSystems:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_14 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_15_Name = "Refrigeration:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_15 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_16_Name = "Generators:Electricity"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_16 = "ValueWhenMaximumOrMinimum"
        peakElecDemOutTabMon.Variable_or_Meter_17_Name = "ElectricityProduced:Facility"
        peakElecDemOutTabMon.Aggregation_Type_for_Variable_or_Meter_17 = "ValueWhenMaximumOrMinimum"

def removePreprocessorMessage(idfVar):
    preprocMsgs = idfVar.idfobjects['Output:PreprocessorMessage'.upper()]
    preprocMsgs[:] = [] #delete all.

def addWindowLibraryToFile(filename):
    with open(filename,'ab') as outfile:
        with open('Window_Avg_wEdits.idf') as infile2:
            outfile.write(infile2.read())

def changeToQuickSim(idfVar):
    # implements QuickSim approach first proposed Glazer and described in PNNL-19961, also used in CBECC-Com
    runPeriods = idfVar.idfobjects['RunPeriod'.upper()]
    if len(runPeriods) == 1:
        origRunPeriod = runPeriods[0]
        beginsAndEnds = [  ['quick1',1,22,1,28],   #week 4
                           ['quick2',4,23,4,29],   #week 17
                           ['quick3',7,23,7,29],   #week 30
                           ['quick4',10,22,10,28],   #week 43
                        ]
        for beginsAndEnd in beginsAndEnds:
            idfVar.copyidfobject(origRunPeriod)
            runPeriods[-1].Name = beginsAndEnd[0]
            runPeriods[-1].Begin_Month = beginsAndEnd[1]
            runPeriods[-1].Begin_Day_of_Month = beginsAndEnd[2]
            runPeriods[-1].End_Month = beginsAndEnd[3]
            runPeriods[-1].End_Day_of_Month = beginsAndEnd[4]
        idfVar.removeidfobject(origRunPeriod)

def changeToAnnualSim(idfVar):
    runPeriods = idfVar.idfobjects['RunPeriod'.upper()]
    if len(runPeriods) > 1:
        runPeriods[1:] = []
    runPeriods[0].Name = "AnnualForDA05"
    runPeriods[0].Begin_Month = 1
    runPeriods[0].Begin_Day_of_Month = 1
    runPeriods[0].End_Month = 12
    runPeriods[0].End_Day_of_Month = 31

def baseFixDSOA(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    fixDSOA(theIdf)
    theIdf.saveas(newFileName)

def baseFixOPHCJntrVAV(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    if bldgCode == 'OutPatientHealthCare':
        jntrRHcl1 = theIdf.getobject('Coil:Heating:Water'.upper(),'Floor 1 Utility Janitor VAV Box Reheat Coil')
        jntrRHcl1.Performance_Input_Method = 'NominalCapacity'
        jntrRHcl1.Rated_Capacity = 30.0
        jntrRHcl2 = theIdf.getobject('Coil:Heating:Water'.upper(),'Floor 1 Nurse Janitor VAV Box Reheat Coil')
        jntrRHcl2.Performance_Input_Method = 'NominalCapacity'
        jntrRHcl2.Rated_Capacity = 30.0
        jntrRHcl2 = theIdf.getobject('Coil:Heating:Water'.upper(),'Floor 1 Bio Haz VAV Box Reheat Coil')
        jntrRHcl2.Performance_Input_Method = 'NominalCapacity'
        jntrRHcl2.Rated_Capacity = 30.0
    theIdf.saveas(newFileName)

def baseFixAptHiCycle(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    if bldgCode == 'ApartmentHighRise':
        alhvacUnitHPW2As = theIdf.idfobjects['AirLoopHVAC:UnitaryHeatPump:WaterToAir'.upper()]
        for alhvacUnitHPW2A in alhvacUnitHPW2As:
            alhvacUnitHPW2A.Heat_Pump_Coil_Water_Flow_Mode = 'ConstantOnDemand'
    theIdf.saveas(newFileName)

##def baseDelExistEMS(oldFileName, newFileName, bldgCode, cityCode):
##    theIdf = IDF(oldFileName)
##    emsToDelete = ['EnergyManagementSystem:Sensor',
##                    'EnergyManagementSystem:Actuator',
##                    'EnergyManagementSystem:ProgramCallingManager',
##                    'EnergyManagementSystem:Program',
##                    'EnergyManagementSystem:GlobalVariable',
##                    'EnergyManagementSystem:OutputVariable',
##                    'EnergyManagementSystem:InternalVariable']
##    for emsObjNm in emsToDelete:
##        emsObjs = theIdf.idfobjects[emsObjNm.upper()]
##        emsObjs[:] = []
##    theIdf.saveas(newFileName)

def getBranchNameUsingNode(idfVar,nodeOnBranch):
    brnchs = idfVar.idfobjects['Branch'.upper()]
    foundBrnchName = ''
    for brnch in brnchs:
        for fldNm in brnch.fieldnames:
            if brnch[fldNm]:
                if brnch[fldNm].lower() == nodeOnBranch.lower():
                    foundBrnchName = brnch.Name
                    #print brnch.Name, nodeOnBranch
                    break
        if foundBrnchName:
            break
    return foundBrnchName


def fixDSOA(idfVar):
    '''
    This is to fix a bug found where the air flow per person gets used during the
    sizing even if the method is set to flow per area
    '''
    dsoas = idfVar.idfobjects['DesignSpecification:OutdoorAir'.upper()]
    setConvergenceTolerance(idfVar)
    for dsoa in dsoas:
        if not dsoa.Outdoor_Air_Flow_per_Person:
            dsoa.Outdoor_Air_Flow_per_Person = '1e-08'
        if not dsoa.Outdoor_Air_Flow_per_Zone:
            dsoa.Outdoor_Air_Flow_per_Zone = '1e-08'
        if not dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area:
            dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area = '1e-08'

def setConvergenceTolerance(idfVar):
    buildings = idfVar.idfobjects['Building'.upper()]
    for building in buildings:
        if building.Loads_Convergence_Tolerance_Value < 0.06:
            building.Loads_Convergence_Tolerance_Value = 0.06
        if building.Temperature_Convergence_Tolerance_Value < 0.5:
            building.Temperature_Convergence_Tolerance_Value = 0.5

# moved PoorEzHt to be part of HC11_VAV since that is just one option in the VENT group of measures
# so the baseline was only being corrected by one of the possible three measures.
#def basePoorEzHt(oldFileName, newFileName, bldgCode, cityCode):
#    theIdf = IDF(oldFileName)
#    modSizSysFor62rep(theIdf)
#    modifyOrAddCtrMechVentPoorEzHt(theIdf)
#    addGenericDSZADHt08(theIdf)
#    makeDSZADpoorHeat(theIdf)
#    theIdf.saveas(newFileName)

def modSizSysFor62rep(idfVar):
    '''
    Modify the Sizing:System object so that the Standard 62.1 report is generated and populated.
    '''
    sizSyss = idfVar.idfobjects["Sizing:System".upper()]
    for sizSys in sizSyss:
        sizSys.Design_Outdoor_Air_Flow_Rate = 'autosize'
        sizSys.System_Outdoor_Air_Method = 'VentilationRateProcedure'

def modifyOrAddCtrMechVentPoorEzHt(idfVar):
    ctrlMechVents = idfVar.idfobjects["Controller:MechanicalVentilation".upper()]
    zones = idfVar.idfobjects['Zone'.upper()]
    ctrlOAs = idfVar.idfobjects["Controller:OutdoorAir".upper()]
    zoneToSys = associateZoneWithSys(idfVar)
    zoneNamesWithSys = zoneToSys.keys()
    zoneDone = {zn:False for zn in zoneNamesWithSys} #create a dictionary for each zone and whether it is part of a Controller:MechanicalVentilation
    for ctrlMechVent in ctrlMechVents:
        #check off all the zones that are already used
        for fieldname in ctrlMechVent.fieldnames:
            possZoneName = ctrlMechVent[fieldname]
            if possZoneName in zoneNamesWithSys:
                zoneDone[possZoneName] = True
    airLoopHVACs = idfVar.idfobjects['AirLoopHVAC'.upper()]
    sizingZones = idfVar.idfobjects['Sizing:Zone'.upper()]
    dsoas = idfVar.idfobjects['DesignSpecification:OutdoorAir'.upper()]
    zoneNameToDsoaName = {sz.Zone_or_ZoneList_Name:sz.Design_Specification_Outdoor_Air_Object_Name for sz in sizingZones}
    for airLoopHVAC in airLoopHVACs:
        for ctrlOA in ctrlOAs:
            if ctrlOA.Return_Air_Node_Name == airLoopHVAC.Supply_Side_Inlet_Node_Name:
                if not ctrlOA.Mechanical_Ventilation_Controller_Name: #if blank add new Controller:MechanicalVentilation
                    idfVar.newidfobject("Controller:MechanicalVentilation".upper())
                    ctrlMechVents[-1].Name = 'mechVent_' + ctrlOA.Name
                    ctrlMechVents[-1].Availability_Schedule_Name = 'qqAlways_1'
                    ctrlMechVents[-1].Demand_Controlled_Ventilation = 'No'
                    ctrlMechVents[-1].System_Outdoor_Air_Method = 'VentilationRateProcedure'
                    ctrlMechVents[-1].Zone_Maximum_Outdoor_Air_Fraction = '1.0'
                    zonesInActiveSys = [k for (k,v) in zoneToSys.iteritems() if v == airLoopHVAC.Name]
                    for i,zone in enumerate(zonesInActiveSys,start=1):
                        ctrlMechVents[-1]['Zone_' + str(i) + '_Name'] = zone
                        ctrlMechVents[-1]['Design_Specification_Outdoor_Air_Object_Name_' + str(i)] = zoneNameToDsoaName[zone]
                        ctrlMechVents[-1]['Design_Specification_Zone_Air_Distribution_Object_Name_' + str(i)] = 'qqDesSpecZnAirDist08'
    for dsoa in dsoas:
        if dsoa.Outdoor_Air_Method == 'Flow/Area':
            if dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area == '0':
                dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area = 1e-08
    # double check to make sure no flow/zone
    for dsoa in dsoas:
        if dsoa.Name in zoneNameToDsoaName.values():
            if dsoa.Outdoor_Air_Method.upper() == 'FLOW/ZONE':
                dsoa.Outdoor_Air_Method = 'sum'
                if dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area == '0' or dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area == '':
                    dsoa.Outdoor_Air_Flow_per_Zone_Floor_Area = 1e-08
    addAlways1(idfVar)

def addGenericDSZADHt08(idfVar):
    genDSZAD = idfVar.newidfobject("DesignSpecification:ZoneAirDistribution".upper())
    genDSZAD.Name = 'qqDesSpecZnAirDist08'
    genDSZAD.Zone_Air_Distribution_Effectiveness_in_Cooling_Mode = 1.0
    genDSZAD.Zone_Air_Distribution_Effectiveness_in_Heating_Mode = 0.8

def makeDSZADpoorHeat(idfVar):
    '''
    modify the DesignSpecification:ZoneAirDistribution Zone Air Distribution Effectiveness in Heating Mode to be 0.8 to represent typical poor design
    '''
    DSZADs = idfVar.idfobjects["DesignSpecification:ZoneAirDistribution".upper()]
    for DSZAD in DSZADs:
        DSZAD.Zone_Air_Distribution_Effectiveness_in_Heating_Mode = 0.8

def baseAutoAll(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    allidfobjects = theIdf.idfobjects
    #wordsToExclude = ['temperature','tolerance','sensible_heat_ratio']
    wordsToExclude = ['temperature',
                      'evaporative',
                      'recovery',
                      'design_outdoor_air_flow_rate',   #Sizing:System
                      'minimum_outdoor_air_flow_rate', #Controller:OutdoorAir
                      'maximum_outdoor_air_flow_rate',  #ZoneHVAC:FourPipeFanCoil
                      #'controller_convergence_tolerance',  #Controller:WaterCoil
                      'outdoor_air_flow_rate'] # ZoneHVAC:PackagedTerminalAirConditioner
    objectsToExclude = ['WaterHeater:Mixed', #remove water heating autosizing to reduce CheckWarmupConvergence errors
                        'Humidifier:Steam:Electric', #shows major change in OfficeLarge
                        #'Coil:Heating:Electric',
                        ]
    #with open('autosizedfield.txt', 'a') as f: #if wanting log file uncomment this line and indent the rest other than the save as line and uncomment the f.write line
    for objname in allidfobjects.keys():
        idfobjects = allidfobjects[objname]
        for idfobject in idfobjects:
            if idfobject.key not in objectsToExclude:
                autofields = autosize_fieldname(idfobject)
                for autofield in autofields:
                    if is_number(idfobject[autofield]):
                        if all(wd not in autofield.lower() for wd in wordsToExclude):
                            #f.write('{}, {}, {}, {}\n'.format( oldFileName,objname,autofield,idfobject[autofield]))
                            #print '{}, {}, {}, {}\n'.format( oldFileName,objname,autofield,idfobject[autofield])
                            idfobject[autofield]= "autosize"
    #addWaterHeaterSizing(theIdf) - remove water heating autosizing to reduce CheckWarmupConvergence errors
    # for chillers, towers and boilers, add sizing factor if none exists if multiple of the same type of equipment are used
    chlrReEIRs = theIdf.idfobjects["Chiller:Electric:ReformulatedEIR".upper()]
    if len(chlrReEIRs) >= 2:
        print "Multiple Chiller:Electric:ReformulatedEIR found"
        for chlrReEIR in chlrReEIRs:
           chlrReEIR.Sizing_Factor = 1.0 / len(chlrReEIRs)
    chlrEIRs = theIdf.idfobjects["Chiller:Electric:EIR".upper()]
    if len(chlrEIRs) >= 2:
        print "Multiple Chiller:Electric:EIR found"
        for chlrEIR in chlrEIRs:
           chlrEIR.Sizing_Factor = 1.0 / len(chlrEIRs)
    twrVars = theIdf.idfobjects["CoolingTower:VariableSpeed".upper()]
    if len(twrVars) >= 2:
        print "Multiple CoolingTower:VariableSpeed found"
        for twrVar in twrVars:
           twrVar.Sizing_Factor = 1.0 / len(twrVars)
    twrTwoSpds = theIdf.idfobjects["CoolingTower:TwoSpeed".upper()]
    if len(twrTwoSpds) >= 2:
        print "Multiple CoolingTower:TwoSpeed found"
        for twrTwoSpd in twrTwoSpds:
           twrTwoSpd.Sizing_Factor = 1.0 / len(twrTwoSpds)
    evapFldClrSSs = theIdf.idfobjects["EvaporativeFluidCooler:SingleSpeed".upper()]
    if len(evapFldClrSSs) >= 2:
        print "Multiple EvaporativeFluidCooler:SingleSpeed found"
        for evapFldClrSS in evapFldClrSSs:
           evapFldClrSS.Sizing_Factor = 1.0 / len(evapFldClrSSs)
    blrHWs = theIdf.idfobjects["Boiler:HotWater".upper()]
    if len(blrHWs) >= 2:
        print "Multiple Boiler:HotWater found"
        for blrHW in blrHWs:
           blrHW.Sizing_Factor = 1.0 / len(blrHWs)
    theIdf.saveas(newFileName)

def addWaterHeaterSizing(idfVar):
    wtrHtSizs = idfVar.idfobjects["WaterHeater:Sizing".upper()]
    wtrHtMixds = idfVar.idfobjects["WaterHeater:Mixed".upper()] #done
    if len(wtrHtSizs) == 0:
        for wtrHtMixds in wtrHtMixds:
            newWtrHtrSiz = idfVar.newidfobject('WaterHeater:Sizing'.upper())
            newWtrHtrSiz.WaterHeater_Name = wtrHtMixds.Name
            newWtrHtrSiz.Design_Mode = "PeakDraw"
            newWtrHtrSiz.Time_Storage_Can_Meet_Peak_Draw = 0.54
            newWtrHtrSiz.Time_for_Tank_Recovery = 1.0
            newWtrHtrSiz.Nominal_Tank_Volume_for_Autosizing_Plant_Connections = 1.0

def autosize_fieldname(idfobject):
    """return autsizeable field names in idfobject"""
    # undocumented stuff in this code
    return [fname for (fname, dct) in zip(idfobject.objls,
                                          idfobject['objidd'])
                                    if dct.has_key('autosizable')]


def basePrivOffc(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    if 'Office' in bldgCode:
        addPrivateOfficeSchedule(theIdf,bldgCode)
    theIdf.saveas(newFileName)

def addPrivateOfficeSchedule(idfVar,bldgCode):
    peops = idfVar.idfobjects['People'.upper()]
    filterKeyword = occuCntlZoneWords[bldgCode]
    for peop in peops:
        curZnNameOrig = peop.Zone_or_ZoneList_Name
        if filterKeyword in curZnNameOrig:
            peop.Number_of_People_Schedule_Name = 'qqPrivateOfficeOccupSch'
    prOffcSch = idfVar.newidfobject('Schedule:Compact'.upper())
    prOffcSch.Name = 'qqPrivateOfficeOccupSch'
    prOffcSch.Schedule_Type_Limits_Name = 'Fraction'
    prOffcSch.Field_1 = 'Through: 12/31'
    prOffcSch.Field_2 = 'For: Weekdays'
    prOffcSch.Field_3 = 'Until: 07:00'
    prOffcSch.Field_4 = '0.0'
    prOffcSch.Field_5 = 'Until: 08:00'
    prOffcSch.Field_6 = '0.057'
    prOffcSch.Field_7 = 'Until: 9:00'
    prOffcSch.Field_8 = '0.92'
    prOffcSch.Field_9 = 'Until: 10:00'
    prOffcSch.Field_10 = '0.67'
    prOffcSch.Field_11 = 'Until: 11:00'
    prOffcSch.Field_12 = '0.7'
    prOffcSch.Field_13 = 'Until: 12:00'
    prOffcSch.Field_14 = '0.69'
    prOffcSch.Field_15 = 'Until: 13:00'
    prOffcSch.Field_16 = '0.48'
    prOffcSch.Field_17 = 'Until: 14:00'
    prOffcSch.Field_18 = '0.6'
    prOffcSch.Field_19 = 'Until: 15:00'
    prOffcSch.Field_20 = '0.67'
    prOffcSch.Field_21 = 'Until: 16:00'
    prOffcSch.Field_22 = '0.64'
    prOffcSch.Field_23 = 'Until: 17:00'
    prOffcSch.Field_24 = '0.64'
    prOffcSch.Field_25 = 'Until: 18:00'
    prOffcSch.Field_26 = '0.46'
    prOffcSch.Field_27 = 'Until: 19:00'
    prOffcSch.Field_28 = '0.27'
    prOffcSch.Field_29 = 'Until: 20:00'
    prOffcSch.Field_30 = '0.13'
    prOffcSch.Field_31 = 'Until: 21:00'
    prOffcSch.Field_32 = '0.026'
    prOffcSch.Field_33 = 'Until: 24:00'
    prOffcSch.Field_34 = '0.0'
    prOffcSch.Field_35 = 'For: SummerDesignDay'
    prOffcSch.Field_36 = 'Until: 06:00'
    prOffcSch.Field_37 = '0.0'
    prOffcSch.Field_38 = 'Until: 22:00'
    prOffcSch.Field_39 = '1.0'
    prOffcSch.Field_40 = 'Until: 24:00'
    prOffcSch.Field_41 = '0.05'
    prOffcSch.Field_42 = 'For: Saturday'
    prOffcSch.Field_43 = 'Until: 07:00'
    prOffcSch.Field_44 = '0.0'
    prOffcSch.Field_45 = 'Until: 08:00'
    prOffcSch.Field_46 = '0.02'
    prOffcSch.Field_47 = 'Until: 9:00'
    prOffcSch.Field_48 = '0.31'
    prOffcSch.Field_49 = 'Until: 10:00'
    prOffcSch.Field_50 = '0.22'
    prOffcSch.Field_51 = 'Until: 11:00'
    prOffcSch.Field_52 = '0.23'
    prOffcSch.Field_53 = 'Until: 12:00'
    prOffcSch.Field_54 = '0.23'
    prOffcSch.Field_55 = 'Until: 13:00'
    prOffcSch.Field_56 = '0.16'
    prOffcSch.Field_57 = 'Until: 14:00'
    prOffcSch.Field_58 = '0.20'
    prOffcSch.Field_59 = 'Until: 15:00'
    prOffcSch.Field_60 = '0.22'
    prOffcSch.Field_61 = 'Until: 24:00'
    prOffcSch.Field_62 = '0.0'
    prOffcSch.Field_63 = 'For: WinterDesignDay'
    prOffcSch.Field_64 = 'Until: 24:00'
    prOffcSch.Field_65 = '0.0'
    prOffcSch.Field_66 = 'For: Sunday Holidays AllOtherDays'
    prOffcSch.Field_67 = 'Until: 24:00'
    prOffcSch.Field_68 = '0.0'

def baseRandOcc(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    modPeopleSchedsToRandWithEMS(theIdf,bldgCode)
    theIdf.saveas(newFileName)

def modPeopleSchedsToRandWithEMS(idfVar,bldgCode):
    peops = idfVar.idfobjects['People'.upper()]
    emsActus = idfVar.idfobjects['EnergyManagementSystem:Actuator'.upper()]
    emsSenss = idfVar.idfobjects['EnergyManagementSystem:Sensor'.upper()]
    emsIntVars = idfVar.idfobjects['EnergyManagementSystem:InternalVariable'.upper()]
    emsProgs = idfVar.idfobjects['EnergyManagementSystem:Program'.upper()]
    # Output:EnergyManagementSystem
    outEMS = idfVar.newidfobject('Output:EnergyManagementSystem'.upper())
    outEMS.Actuator_Availability_Dictionary_Reporting = 'Verbose'
    outEMS.Internal_Variable_Availability_Dictionary_Reporting = 'Verbose'
    outEMS.EMS_Runtime_Language_Debug_Output_Level = 'ErrorsOnly'
    # EnergyManagementSystem:Sensor
    origPeopSchNames = []
    for peop in peops:
        if peop.Number_of_People_Schedule_Name not in origPeopSchNames:
            origPeopSchNames.append(peop.Number_of_People_Schedule_Name.replace(' ','_'))
    for origPeopSchName in origPeopSchNames:
        idfVar.newidfobject('EnergyManagementSystem:Sensor'.upper())
        emsSenss[-1].Name = origPeopSchName + '_emsOrigPeopSch'
        emsSenss[-1].OutputVariable_or_OutputMeter_Index_Key_Name = origPeopSchName
        emsSenss[-1].OutputVariable_or_OutputMeter_Name = 'Schedule Value'
    # people output variable
    outVarPeop = idfVar.newidfobject('Output:Variable'.upper())
    outVarPeop.Key_Value = '*'
    outVarPeop.Variable_Name = 'Zone People Occupant Count'
    outVarPeop.Reporting_Frequency = 'Timestep'
    # EnergyManagementSystem:ProgramCallingManager
    emsProgCallMan = idfVar.newidfobject('EnergyManagementSystem:ProgramCallingManager'.upper())
    emsProgCallMan.Name = 'OccupancyModificationPrograms'
    emsProgCallMan.EnergyPlus_Model_Calling_Point = 'EndOfZoneTimestepAfterZoneReporting' # need to do this to keep all schedules
    # set up the random number seed to a consistent value
    emsProgCallRandSeed = idfVar.newidfobject('EnergyManagementSystem:ProgramCallingManager'.upper())
    emsProgCallRandSeed.Name = 'EarlyInSimulation'
    emsProgCallRandSeed.EnergyPlus_Model_Calling_Point = 'BeginNewEnvironment'
    emsProgCallRandSeed.Program_Name_1 = 'EstablishRandomSeed'
    emsProgCallRandSeed.Program_Name_2 = 'WarmUpFlagOn'
    emsProgRandSeed = idfVar.newidfobject('EnergyManagementSystem:Program'.upper())
    emsProgRandSeed.Name = 'EstablishRandomSeed'
    emsProgRandSeed.Program_Line_1 = 'SET randomSeed = @SeedRandom 50343.35545' #from random.org 1 to 100000 twice
    #after warmup
    emsProgCallAfterWarmup = idfVar.newidfobject('EnergyManagementSystem:ProgramCallingManager'.upper())
    emsProgCallAfterWarmup.Name = 'AfterWarmup'
    emsProgCallAfterWarmup.EnergyPlus_Model_Calling_Point = 'AfterNewEnvironmentWarmUpIsComplete'
    emsProgCallAfterWarmup.Program_Name_1 = 'WarmUpFlagOff'
    #create a global variable to hold the warmup status
    emsGlobVar = idfVar.newidfobject('EnergyManagementSystem:GlobalVariable'.upper())
    emsGlobVar.Erl_Variable_1_Name = 'qqWarmUpFlag'
    #program to set warmup flag to on
    emsProgWarmUpOn = idfVar.newidfobject('EnergyManagementSystem:Program'.upper())
    emsProgWarmUpOn.Name = 'WarmUpFlagOn'
    emsProgWarmUpOn.Program_Line_1 = 'SET qqWarmUpFlag = 1'
    #program to set warmup flag to off
    emsProgWarmUpOff = idfVar.newidfobject('EnergyManagementSystem:Program'.upper())
    emsProgWarmUpOff.Name = 'WarmUpFlagOff'
    emsProgWarmUpOff.Program_Line_1 = 'SET qqWarmUpFlag = 0'

    # go through all the people objects
    filterKeyword = occuCntlZoneWords[bldgCode]
    for peop in peops:
        curZnNameOrig = peop.Zone_or_ZoneList_Name
        curZnNameNoSpace = curZnNameOrig.replace(' ','_')
        curPeopNameOrig = peop.Name
        curPeopNameNoSpace = curPeopNameOrig.replace(' ','_')
        if filterKeyword in curZnNameOrig:
            # EnergyManagementSystem:Actuator
            idfVar.newidfobject('EnergyManagementSystem:Actuator'.upper())
            emsActus[-1].Name = curPeopNameNoSpace + '_emsPeopleActuator'
            emsActus[-1].Actuated_Component_Unique_Name = curPeopNameOrig
            emsActus[-1].Actuated_Component_Type = 'People'
            emsActus[-1].Actuated_Component_Control_Type = 'Number of People'
            # EnergyManagementSystem:InternalVariable
            idfVar.newidfobject('EnergyManagementSystem:InternalVariable'.upper())
            emsIntVars[-1].Name = curPeopNameNoSpace + '_emsDesignPeopleCount'
            emsIntVars[-1].Internal_Data_Index_Key_Name = curPeopNameOrig
            emsIntVars[-1].Internal_Data_Type = 'People Count Design Level'
            # EnergyManagementSystem:Program
            idfVar.newidfobject('EnergyManagementSystem:Program'.upper())
            emsProgs[-1].Name = curPeopNameNoSpace + '_emsProgAltPeop'
            emsProgs[-1].Program_Line_1 =  'IF (qqWarmUpFlag == 0)'
            emsProgs[-1].Program_Line_2 =  '  SET randomValue = @RandomUniform 0.0 1.0'
            emsProgs[-1].Program_Line_3 =  '  IF (randomValue < ' + peop.Number_of_People_Schedule_Name.replace(' ','_') + '_emsOrigPeopSch)'
            emsProgs[-1].Program_Line_4 =  '    SET ' + curPeopNameNoSpace + '_emsPeopleActuator = ' + curPeopNameNoSpace + '_emsDesignPeopleCount'
            emsProgs[-1].Program_Line_5 =  '  ELSE'
            emsProgs[-1].Program_Line_6 =  '    SET ' + curPeopNameNoSpace + '_emsPeopleActuator =  0.0 '
            emsProgs[-1].Program_Line_7 =  '  ENDIF'
            emsProgs[-1].Program_Line_8 =  'ELSE'
            emsProgs[-1].Program_Line_9 =  '  SET ' + curPeopNameNoSpace + '_emsPeopleActuator =  Null '
            emsProgs[-1].Program_Line_10 = 'ENDIF'
            # add to the list of programs
            appendFieldValue(emsProgCallMan, curPeopNameNoSpace + '_emsProgAltPeop')

def baseTrnsfrmr(oldFileName, newFileName, bldgCode, cityCode):
    theIdf = IDF(oldFileName)
    transformers = theIdf.idfobjects["ElectricLoadCenter:Transformer".upper()]
    #print transformers
    if len(transformers) == 0:    #some of the PNL prototype buildings include transformers but some do not
        theIdf.newidfobject("ElectricLoadCenter:Transformer".upper())
        adjustTransformerCapacity(theIdf,oldFileName)
        transformers[-1].Name = "AddedTransformerA"
        transformers[-1].Performance_Input_Method = "NominalEfficiency"
        transformers[-1].Meter_1_Name = "InteriorEquipment:Electricity" #assume just the interior equipment that is plugged in by occupants
    else:
        print "--TRANSFORMER FOUND:", transformers[0].Name
        if  transformers[0].Meter_1_Name:
            print "     ", transformers[0].Meter_1_Name
        if  transformers[0].Meter_2_Name:
            print "     ", transformers[0].Meter_2_Name
        if  transformers[0].Meter_3_Name:
            print "     ", transformers[0].Meter_3_Name
    #use the existing transformer or newly added one
    transformer = transformers[-1] #get the last transformer, it is the one we just added
    #put in baseline efficiency
    # use values from table 8.1 of 90.1-2010 for three phase
    ratedkVA = transformer.Rated_Capacity / 1000.0  # convert kVA to VA (assuming 1 kVA = 1kW, no reative component)
    if ratedkVA <= 15:
        transformer.Nameplate_Efficiency = 0.970
    elif ratedkVA <= 30:
        transformer.Nameplate_Efficiency = 0.975
    elif ratedkVA <= 45:
        transformer.Nameplate_Efficiency = 0.977
    elif ratedkVA <= 75:
        transformer.Nameplate_Efficiency = 0.980
    elif ratedkVA <= 112.5:
        transformer.Nameplate_Efficiency = 0.982
    elif ratedkVA <= 150:
        transformer.Nameplate_Efficiency = 0.983
    elif ratedkVA <= 225:
        transformer.Nameplate_Efficiency = 0.985
    elif ratedkVA <= 300:
        transformer.Nameplate_Efficiency = 0.986
    elif ratedkVA <= 500:
        transformer.Nameplate_Efficiency = 0.987
    elif ratedkVA <= 750:
        transformer.Nameplate_Efficiency = 0.988
    elif ratedkVA <= 1000:
        transformer.Nameplate_Efficiency = 0.989
    else:
        transformer.Nameplate_Efficiency = 0.989
    adjustTransformerCapacity(theIdf,oldFileName)
    theIdf.saveas(newFileName)

def adjustTransformerCapacity(idfVar,oldFileName, multiplier = 1.33):
    power = getMaxPowerFromTabularXML(oldFileName)
    capacity = power * multiplier
    transformers = idfVar.idfobjects["ElectricLoadCenter:Transformer".upper()]
    for transformer in transformers:
        transformer.Rated_Capacity =  capacity

def getMaxPowerFromTabularXML(fileName):
    fileRoot,fileExt = os.path.splitext(fileName)
    xmlFileName = "{}Table.xml".format(fileRoot)
    missingMaxPower = 10000000 #provide a high default value for when xml file does not exist
    if os.path.exists(xmlFileName):
        tree = ET.parse(xmlFileName)
        root = tree.getroot()
        intEquipElecString = getTextFromEPXML(root, "EnergyMeters","Entire Facility","AnnualAndPeakValuesElectricity","InteriorequipmentElectricity","ElectricityMaximumValue")
        if is_number(intEquipElecString):
            intEquipPower = float(intEquipElecString)
        else:
            intEquipPower = missingMaxPower
        wiredLtgElecString = getTextFromEPXML(root, "EnergyMeters","Entire Facility","AnnualAndPeakValuesElectricity","WiredLtgElectricity","ElectricityMaximumValue")
        if is_number(wiredLtgElecString):
            wiredLtgElec = float(wiredLtgElecString)
        else:
            wiredLtgElec = 0
        maxPower = intEquipPower + wiredLtgElec
        print "intEquipPower, wiredLtgElec", intEquipPower, wiredLtgElec
    else:
        maxPower = missingMaxPower
    return maxPower

def getTextFromEPXML(root, reportS, forS, subRepS, nameS, headS):
    for repEl in root.findall('./' + reportS):
        if repEl.find('for').text == forS:
            for subRepEl in repEl.findall('./' + subRepS):
                if subRepEl.find('name').text == nameS:
                    resultString = subRepEl.find(headS).text
                    if resultString != None:
                        return resultString
    return "None"

# ==================================================== END OF BASELINES =========================

def measDA05_DyLtFix_ignorePre(oldFileName, utilFileName, bldgCode, cityCode, optionCode):
    theIdf = IDF(oldFileName)
    addLiteSchReport(theIdf)
    addReportingObjects(theIdf)
    changeToAnnualSim(theIdf)
    dayLtCntrls = theIdf.idfobjects['Daylighting:Controls'.upper()]
    #from the EO04 script deterimined that all files contain only BuildingSurface:Detailed
    bldgSurfDets = theIdf.idfobjects["BuildingSurface:Detailed".upper()]
    #from the EF01 script, deterimined that all files contain only FenestrationSurface:Detailed
    feneSurfs = theIdf.idfobjects['FenestrationSurface:Detailed'.upper()]
    zones = theIdf.idfobjects['Zone'.upper()]
    illumMap = theIdf.idfobjects['Output:IlluminanceMap'.upper()]
    zoneNames = [zone.Name for zone in zones]
    dayLitZoneNames = [dayLtCntrl.Zone_Name  for dayLtCntrl in dayLtCntrls if dayLtCntrl.Zone_Name in zoneNames]
    #resume main processing
    for zone in zones:
        zoneArea = modeleditor.zonearea(theIdf, zone.Name)
        bldgSurfDetInZone = [sf for sf in bldgSurfDets if sf.Zone_Name == zone.Name]
        bldgSurfDetInZoneNames = [sf.Name for sf in bldgSurfDetInZone]
        feneInZone = [fene for fene in feneSurfs if fene.Building_Surface_Name in bldgSurfDetInZoneNames]
        surfXs = [sf.Vertex_1_X_coordinate for sf in bldgSurfDetInZone]
        surfXs.extend([sf.Vertex_3_X_coordinate for sf in bldgSurfDetInZone])
        surfYs = [sf.Vertex_1_Y_coordinate for sf in bldgSurfDetInZone]
        surfYs.extend([sf.Vertex_3_Y_coordinate for sf in bldgSurfDetInZone])
        surfZs = [sf.Vertex_1_Z_coordinate for sf in bldgSurfDetInZone]
        surfZs.extend([sf.Vertex_3_Z_coordinate for sf in bldgSurfDetInZone])
        #print zone.Name,feneInZone,bldgSurfDetInZoneNames
        if len(feneInZone)>0:
            #must add a Daylighting:Controls object for all zones with windows that do not have one
            if not zone.Name in dayLitZoneNames:
                surfZs.extend([sf.Vertex_3_Z_coordinate for sf in bldgSurfDetInZone])
                theIdf.newidfobject('Daylighting:Controls'.upper())
                dayLtCntrls[-1].Zone_Name = zone.Name
                dayLtCntrls[-1].Total_Daylighting_Reference_Points = 1
                dayLtCntrls[-1].Illuminance_Setpoint_at_First_Reference_Point = 500
                dayLtCntrls[-1].Lighting_Control_Type = 1
                dayLtCntrls[-1].Minimum_Input_Power_Fraction_for_Continuous_Dimming_Control = 0.26
                dayLtCntrls[-1].Minimum_Light_Output_Fraction_for_Continuous_Dimming_Control = 0.10
                dayLtCntrls[-1].Glare_Calculation_Azimuth_Angle_of_View_Direction_Clockwise_from_Zone_y_Axis = 0
                dayLtCntrls[-1].Fraction_of_Zone_Controlled_by_First_Reference_Point = 0.001
                #just put in the center of the zone - it doesn't matter since it is required for
                dayLtCntrls[-1].X_Coordinate_of_First_Reference_Point = (min(surfXs) + max(surfXs)) / 2
                dayLtCntrls[-1].Y_Coordinate_of_First_Reference_Point = (min(surfYs) + max(surfYs)) / 2
                dayLtCntrls[-1].Z_Coordinate_of_First_Reference_Point = (min(surfZs) + max(surfZs)) / 2
            #no files include Output:IlluminanceMap so just add it directly
            theIdf.newidfobject('Output:IlluminanceMap'.upper())
            illumMap[-1].Name = "map-" + zone.Name
            illumMap[-1].Zone_Name = zone.Name
            illumMap[-1].Z_height = min(surfZs) + 0.762 #2.5 feet above floor height
            illumMap[-1].X_Minimum_Coordinate = min(surfXs) + 0.5 #move coordinates inward from the edge of the zone
            illumMap[-1].X_Maximum_Coordinate = max(surfXs) - 0.5
            illumMap[-1].Y_Minimum_Coordinate = min(surfYs) + 0.5
            illumMap[-1].Y_Maximum_Coordinate = max(surfYs) - 0.5
            spacing = 1 #put a sensor every meter (approx)
            numXpts = math.ceil((max(surfXs) - min(surfXs))/spacing)
            numYpts = math.ceil((max(surfYs) - min(surfYs))/spacing)
            numTotPts = numXpts * numYpts
            if numTotPts >= 2500: #energyplus does not allow more than 2500 points total
                numXpts = math.floor(numXpts * 2500/numTotPts)
                numYpts = math.floor(numYpts * 2500/numTotPts)
            illumMap[-1].Number_of_X_Grid_Points = numXpts
            illumMap[-1].Number_of_Y_Grid_Points = numYpts
    theIdf.saveas(utilFileName)

def addLiteSchReport(theIdf):
    lites = theIdf.idfobjects['Lights'.upper()]
    outVars = theIdf.idfobjects['Output:Variable'.upper()]
    for outVar in outVars:
        outVar.Reporting_Frequency = 'Hourly'
    liteSchs = []
    for lite in lites:
        zoneToSchMap[lite.Zone_or_ZoneList_Name] = lite.Schedule_Name
        if lite.Schedule_Name not in liteSchs:
            liteSchs.append(lite.Schedule_Name)
    for liteSch in liteSchs:
        theIdf.newidfobject('Output:Variable'.upper())
        outVars[-1].Key_Value = liteSch
        outVars[-1].Variable_Name = 'Schedule Value'
        outVars[-1].Reporting_Frequency = 'Hourly'
    #print zoneToSchMap

def postDA05_DyLtFix_ignorePre(utilFileName, bldgCode, cityCode):
    mapData = readMapFile(utilFileName,bldgCode,cityCode)
    with open('mapData.txt', 'wt') as out:
        pprint(mapData, stream=out)
    cPickle.dump(mapData, open( "mapData.p", "wb" ) )
    mapData = cPickle.load( open( "mapData.p", "rb" ) )
    existSch = readExistingSchedule(utilFileName)
    with open('existSch.txt', 'wt') as out:
        pprint(existSch, stream=out)
    cPickle.dump(existSch, open( "existSch.p", "wb" ) )
    existSch = cPickle.load( open( "existSch.p", "rb" ) )
    finalSch = combineSchedules(mapData,existSch)
    with open('finalSch.txt', 'wt') as out:
        pprint(finalSch, stream=out)
    cPickle.dump(finalSch, open( "finalSch.p", "wb" ) )
    createScheduleFile(utilFileName,finalSch)
    deleteMapFile(utilFileName)

def deleteMapFile(utilFileName):
    idfFileRoot,idfFileExt = os.path.splitext(utilFileName)
    mapFile = idfFileRoot + "Map.csv"
    if os.path.exists(mapFile):
        os.remove(mapFile)

def readMapFile(utilFileName,bldgCode,cityCode):
    idfFileRoot,idfFileExt = os.path.splitext(utilFileName)
    mapFile = idfFileRoot + "Map.csv"
    # The map file consists of three different kinds of lines:
    #
    #Date/Time,PERIMETER_BOT_ZN_1:CHICAGO_IL_USA COOLING .4% CONDITIONS DB=>MWB:MAP-PERIMETER_BOT_ZN_1 at 0.76m Illuminance [lux] (Hourly),RefPt1=(3.05:1.52:0.76),RefPt2=(24.96:1.52:0.76),,
    # 07/21 05:00,(0.00;0.00)=,(1.02;0.00)=,(2.04;0.00)=,(3.06;0.00)=,(4.07;0.00)=,(5.09;0.00)=,(6.11;0.00)=,(7.13;0.00)=,(8.15;0.00)=,(9.17;0.00)=,(10.19;0.00)=,(11.20;0.00)=,(12.22;0.00)=,(13.24;0.00)=,(14.26;0.00)=,(15.28;0.00)=,(16.30;0.00)=,(17.32;0.00)=,(18.33;0.00)=,(19.35;0.00)=,(20.37;0.00)=,(21.39;0.00)=,(22.41;0.00)=,(23.43;0.00)=,(24.45;0.00)=,(25.46;0.00)=,(26.48;0.00)=,(27.50;0.00)=,(28.52;0.00)=,(29.54;0.00)=,(30.56;0.00)=,(31.58;0.00)=,(32.59;0.00)=,(33.61;0.00)=,(34.63;0.00)=,(35.65;0.00)=,(36.67;0.00)=,(37.69;0.00)=,(38.71;0.00)=,(39.73;0.00)=,(40.74;0.00)=,(41.76;0.00)=,(42.78;0.00)=,(43.80;0.00)=,(44.82;0.00)=,(45.84;0.00)=,(46.86;0.00)=,(47.87;0.00)=,(48.89;0.00)=,(49.91;0.00)=
    #(0.00;0.00)=,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2,2
    #
    # The "Date/Time" line is the start of a new day for each zone
    # The timestamp line is repeated for each hour
    # The "(0:00;" line contains data
    bundle = []
    zoneAndData = {}
    zoneName = ''
    julianHr = 0
    if os.path.exists(mapFile):
        with open(mapFile) as f:
            for line in f:
                if line[0] == 'D':    #Date/Time day start line
                    if bundle: #not empty
                        fracPowAvg = processIllumData(bundle,bldgCode,zoneName)
                        zoneAndData[zoneName][julianHr] = fracPowAvg
                        bundle = []
                    words = line.split(',')
                    subWords = words[1].split(':')
                    zoneName = subWords[0]
                    #add new list for the zone if it does not already exist
                    if not zoneName in zoneAndData.keys():
                        zoneAndData[zoneName] = [1.0 for v in range(8760)]
                        print "NEW: " + zoneName
                elif line[0] == ' ':  #Timestamp line
                    if bundle: #not empty
                        fracPowAvg = processIllumData(bundle,bldgCode,zoneName)
                        zoneAndData[zoneName][julianHr] = fracPowAvg
                        bundle = []
                    words = line.split(',')
                    julianHr = monthDayHourToJulian(words[0]) #date and time in "01/01 08:00" format
                elif line[0] == '(':  #(0.00 data line
                    bundle.append(line)
        #finish up the last set of lines in the file
        fracPowAvg = processIllumData(bundle,bldgCode,zoneName)
        zoneAndData[zoneName][julianHr] = fracPowAvg
        for nameOfZone in zoneAndData.keys():
            x = zoneAndData[nameOfZone]
            print nameOfZone, math.fsum(x)/8760,len(x)
            #print x
    else:
        print "The file: " + mapFile + " was NOT FOUND."
    return zoneAndData

def processIllumData(linesOfData,bldgName,zoneName):
    loweredSetPointCase = False  #change the 500 default lux to 300 default lux
    #print len(linesOfData)
    countOfIllum = 0
    sumOfPowerFrac = 0
    bldgZoneCode = bldgName + '|' + zoneName
    defaultSetPoint = 500
    if bldgZoneCode in specialIllumSetpt.keys():
        setPoint = specialIllumSetpt[bldgZoneCode]
    else:
        setPoint = defaultSetPoint
    if loweredSetPointCase:
        adjustmentRatio = 3./5. #this is assuming 300 lux instead of 500
        setPoint = setPoint * adjustmentRatio
    for line in linesOfData:
        words = line.split(',')
        remainWords = words[1:]
        for illum in remainWords:
            countOfIllum = countOfIllum + 1
            illumVal = float(illum)
            liteFrac, powerFrac = dayLightControl(setPoint,illumVal)
            sumOfPowerFrac = sumOfPowerFrac + powerFrac
    avgPowFrac = sumOfPowerFrac / countOfIllum
#    print "  ", countOfIllum, sumOfPowerFrac
    return avgPowFrac

def dayLightControl(illumSetPoint,illum):
    minLightFrac = 0.1
    minPowFrac = 0.26 #this is not appropriate for LEDs which might be lower than 0.1 since efficiency increases at lower loads
    fracLite = 0.0
    fracPow = 0.0
    if (illum <= illumSetPoint):
        fracLite = float(illumSetPoint - illum) / float(illumSetPoint)
    if fracLite >= minLightFrac:
        fracPow = (fracLite + (1 - fracLite) * minPowFrac - minLightFrac) / ( 1 - minLightFrac)
    return fracLite,fracPow


def monthDayHourToJulian(timestamp):
    parts = timestamp.split() #divide 01/01 from 08:00
    daypieces = parts[0].split('/')
    mon = int(daypieces[0])
    day = int(daypieces[1])
    hourpieces = parts[1].split(':')
    hr = int(hourpieces[0])
    if mon == 1:
        offset = 1
    elif mon == 2:
        offset = 32
    elif mon == 3:
        offset = 60
    elif mon == 4:
        offset = 91
    elif mon == 5:
        offset = 121
    elif mon == 6:
        offset = 152
    elif mon == 7:
        offset = 182
    elif mon == 8:
        offset = 213
    elif mon == 9:
        offset = 244
    elif mon == 10:
        offset = 274
    elif mon == 11:
        offset = 305
    elif mon == 12:
        offset = 335
    hrOfYear = (offset + day - 2) * 24 + hr
    return hrOfYear

def readExistingSchedule(utilFileName):
    idfFileRoot,idfFileExt = os.path.splitext(utilFileName)
    varFile = idfFileRoot + ".csv"
    zoneMapLong = {}
    zoneExistLiteSchIndx = {}
    zoneExistLiteSch = {}
    for k,v in zoneToSchMap.items():
        #BLDG_LIGHT_SCH:Schedule Value [](Hourly)
        zoneMapLong[k.upper()] = '{}:Schedule Value [](Hourly)'.format(v.upper())
    firstLine = True
    lineCount = 0
    pastDesignDays = False
    if os.path.exists(varFile):
        with open(varFile) as f:
            for line in f:
                words = line.split(',')
                if firstLine:
                    for k,v in zoneMapLong.items():
                        for inx,val in enumerate(words):
                            if v==val.strip():
                                zoneExistLiteSchIndx[k] = inx
                                #zoneExistLiteSch[k] = []
                                zoneExistLiteSch[k] = [0.0 for v in range(8760)] #Set default value to zero for schedule
                    firstLine = False
                else:
                    curJulian =  monthDayHourToJulian(words[0])
                    if not pastDesignDays and curJulian == 1: #wait until find 01/01
                        pastDesignDays = True
                        lineCount = 0
                    if pastDesignDays:
                        for k,v in zoneExistLiteSchIndx.items():
                            if len(words) > v and k in zoneExistLiteSch and curJulian < 8760:
#                                print lineCount
                                try:
                                    zoneExistLiteSch[k][curJulian] = float(words[v])
                                except ValueError:
                                    zoneExistLiteSch[k][curJulian] = 0.0
                        lineCount = lineCount + 1
    else:
        print "File does not exist: ", varFile
    return zoneExistLiteSch

def combineSchedules(schMap,schExist):
    combined = {}
    #print "schMap"
    #print schMap
    #print "schExist"
    #print schExist
    for mapName,mapValues in schMap.items():
        if mapName in schExist.keys():
            fromExist = schExist[mapName]
            tempList = []
            for idx,mapValue in enumerate(mapValues):
                if idx <= len(schExist[mapName]):
                    tempList.append(mapValue * schExist[mapName][idx])
            combined[mapName] = tempList
    return combined

def createScheduleFile(utilFileName,data):
    idfFileRoot,idfFileExt = os.path.splitext(utilFileName)
    schFile = idfFileRoot + "-liteSch.csv"
    print schFile
    f = open(schFile,'w')
    row = ['timestamp']
    namesOfZones = data.keys()
    row.extend(namesOfZones)
    f.write(','.join(row) + '\n')
    for hr in range(8760):
        row = [str(hr),]
        for zn in namesOfZones:
            row.append(str(data[zn][hr]))
        f.write(','.join(row) + '\n')
    f.close

# ==================================================== BEGINNING OF GENERAL SUPPORT FUNCTIONS =========================

def appendFieldValue(epObj,appendValue):
    flds = epObj.fieldnames
    revFlds = reversed(flds)
    lastBlankField = ''
    for fld in revFlds:
        if epObj[fld] == '':
            lastBlankField = fld
        else:
            break
    if lastBlankField != '':
        epObj[lastBlankField] = appendValue

def prependFieldValue(epObj,prependValue):
    #note does not change the first field since it is usually a name but
    #shifts all other fields later and inserts the prepend value into the second field
    flds = epObj.fieldnames
    fldVals = [epObj[f] for f in flds]
    for i,fld in enumerate(flds):
        if i <= 1:
            epObj[fld] = fldVals[i] #do nothing
        elif i == 2:
            epObj[fld] = prependValue
        else:
            if fldVals[i - 1] != '':
                epObj[fld] = fldVals[i - 1]

def printFieldNames(epObj):
    print ""
    for fld in epObj.fieldnames:
        if fld == 'key':
            print epObj[fld]
        else:
            print "        x.{} = 0 ".format(fld)

def delObject(idfVar,epObjName,nameOfIt):
    toDelete = idfVar.getobject(epObjName.upper(),nameOfIt)
    idfVar.removeidfobject(toDelete)

def associateZoneWithSys(idfVar):
    airLoopHVACs = idfVar.idfobjects["AirLoopHVAC".upper()]
    zones = idfVar.idfobjects["Zone".upper()]
    equipConns = idfVar.idfobjects["ZoneHVAC:EquipmentConnections".upper()]
    retPlens = idfVar.idfobjects["AirLoopHVAC:ReturnPlenum".upper()]
    zoneMixers = idfVar.idfobjects["AirLoopHVAC:ZoneMixer".upper()]
    zoneToSys = {}
    for zone in zones:
#            print "Zone.Name: ",zone.Name
        for equipConn in equipConns:
            if zone.Name == equipConn.Zone_Name:
#                    print " ZoneHVAC:EquipmentConnections.Zone_Return_Air_Node_Name: ", equipConn.Zone_Return_Air_Node_Name
                mixPlenOutlet = equipConn.Zone_Return_Air_Node_Name
                for retPlen in retPlens:
                    for retPlenFieldName in retPlen.fieldnames:
                        if retPlen[retPlenFieldName] and 'Inlet' in retPlenFieldName:
                            if equipConn.Zone_Return_Air_Node_Name == retPlen[retPlenFieldName]:
#                                    print "  AirLoopHVAC:ReturnPlenum.Outlet_Node_Name: ", retPlen.Outlet_Node_Name
                                mixPlenOutlet = retPlen.Outlet_Node_Name
                for zoneMixer in zoneMixers:
                    for zoneMixerFieldName in zoneMixer.fieldnames:
                        if zoneMixer[zoneMixerFieldName] and 'Inlet' in zoneMixerFieldName:
                            if mixPlenOutlet == zoneMixer[zoneMixerFieldName]:
#                                    print "   AirLoopHVAC:ZoneMixer.Outlet_Node_Name: ", zoneMixer.Outlet_Node_Name
                                for airLoopHVAC in airLoopHVACs:
                                    if airLoopHVAC.Demand_Side_Outlet_Node_Name == zoneMixer.Outlet_Node_Name:
#                                            print "    AirLoopHVAC.Name: ",airLoopHVAC.Name
                                        zoneToSys[zone.Name] = airLoopHVAC.Name
    return zoneToSys

def associatePTACwithZone(idfVar):
    PTACtoZone = {}
    zones = idfVar.idfobjects["Zone".upper()]
    PTACs = idfVar.idfobjects["ZoneHVAC:PackagedTerminalAirConditioner".upper()]
    equipConns = idfVar.idfobjects["ZoneHVAC:EquipmentConnections".upper()]
    zoneEquipLists = idfVar.idfobjects["ZoneHVAC:EquipmentList".upper()]
    for PTAC in PTACs:
        for zoneEquipList in zoneEquipLists:
            #always assume to be second item in list after AirTerminal:SingleDuct:Uncontrolled
            if PTAC.Name == zoneEquipList.Zone_Equipment_2_Name:
                for equipConn in equipConns:
                    if equipConn.Zone_Conditioning_Equipment_List_Name == zoneEquipList.Name:
                        PTACtoZone[PTAC.Name] = equipConn.Zone_Name
    return PTACtoZone

def containKeyword(stringIn,subStringList): # used by IE03, IL05
    subStringListUpper = [s.upper() for s in subStringList]
    stringInUpper = stringIn.upper()
    for subStr in subStringListUpper:
        if subStr in stringInUpper:
            return True
    return False

def is_number(s): # used by IL05
    try:
        float(s)
        return True
    except ValueError:
        return False

def returnCopyOfObj(idfVar,epObj):
    """ Return a copy of the object provided """
    listOfEpObjs = idfVar.idfobjects[epObj.key.upper()]
    idfVar.copyidfobject(epObj)
    return listOfEpObjs[-1]

def addAlways1(idfVar):
    schds = idfVar.idfobjects['Schedule:Compact'.upper()]
    found = False
    for sch in schds:
        if sch.Name == 'qqAlways_1':
            found = True
    if not found:
        alwaysOneSchObj = idfVar.newidfobject("Schedule:Compact".upper())
        alwaysOneSchObj.Name = "qqAlways_1"
        alwaysOneSchObj.Schedule_Type_Limits_Name = "Any Number"
        alwaysOneSchObj.Field_1 = "Through: 12/31"
        alwaysOneSchObj.Field_2 = "For: AllDays"
        alwaysOneSchObj.Field_3 = "Until: 24:00"
        alwaysOneSchObj.Field_4 = "1.0"

def addAlways0(idfVar):
    schds = idfVar.idfobjects['Schedule:Compact'.upper()]
    found = False
    for sch in schds:
        if sch.Name == 'qqAlways_0':
            found = True
    if not found:
        alwaysOneSchObj = idfVar.newidfobject("Schedule:Compact".upper())
        alwaysOneSchObj.Name = "qqAlways_0"
        alwaysOneSchObj.Schedule_Type_Limits_Name = "Any Number"
        alwaysOneSchObj.Field_1 = "Through: 12/31"
        alwaysOneSchObj.Field_2 = "For: AllDays"
        alwaysOneSchObj.Field_3 = "Until: 24:00"
        alwaysOneSchObj.Field_4 = "0.0"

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

    climateZone = cityToCZdict[cityCode]
    buildDict = weightDict[bldgCode]
    if climateZone in buildDict:
        weight = buildDict[climateZone]
    else:
        weight = 0.0
    print 'Weighting for {} in {}({}) is {}'.format(bldgCode, cityCode, climateZone, weight)
    return weight

# ==================================================== END OF GENERAL SUPPORT FUNCTIONS =========================

# ==================================================== BEGINNING OF SIMULATION MANAGEMENT =========================


def reportNewErrMsgs(origIdfFileName,revisedIdfFileName,errorSummaryFileName):
    origErrFile = makeERRfileName(origIdfFileName)
    revisedErrFile = makeERRfileName(revisedIdfFileName)
    if os.path.exists(origErrFile) and os.path.exists(revisedIdfFileName):
        epErrIncProc.epErrIncProc(['epErrIncProc',origErrFile,revisedErrFile,errorSummaryFileName])

def selectOption(kindOfSelect, bldgCode, cityCode, optionFiles):
    # take the list of file names and parse them into pieces that will ultimately be colums in the full result spreadsheet
    # each row of the output file consists of four pieces:
    #    initialColumn: 'recordType','errMsg' (where record type is base, baseSelect, measure, measureSelect, util or ERROR)
    #    optionFileDesc: 'bldgCode', 'cityCode', 'counter','ID','optID', 'compName','path', 'file'
    #    computedColumn: 'siteEnergy','incCumPercSiteEnergy','incIndPercSiteEnergy', 'sourceEnergy','incCumPercSourceEnergy','incIndPercSourceEnergy'
    #    extractedResult: the extracted values based on the results of the file and the XTR file
    #
    # Set up names of result summary files
    fullResultsFileName = '{}-{}-fullResults.csv'.format(bldgCode,cityCode)
    selectResultsFileName = '{}-{}-selectResults.csv'.format(bldgCode,cityCode)
    # Set up the default values for the initialcolumns assuming no error or message
    initialColumnHeaders = ['recordType','errMsg']
    computedColumnHeaders = ['siteEnergy','siteEnergyChange','percSiteEnergySave','incCumPercSiteEnergy','incIndPercSiteEnergy',
                             'siteEUI', 'siteEUIchange',
                             'sourceEnergy','sourceEnergyChange','percSourceEnergySave','incCumPercSourceEnergy','incIndPercSourceEnergy',
                             'sourceEUI', 'sourceEUIchange',
                             'timeNotASH55SumWint','timeNotASH55SumWintChange',
                             'timeSetPtNotMetOccHeat','timeSetPtNotMetOccHeatChange',
                             'timeSetPtNotMetOccCool','timeSetPtNotMetOccCoolChange']
    optionFileDescHeaders = ['bldgCode', 'cityCode', 'counter','ID','optID', 'compName','path', 'file']
    if kindOfSelect == 'baseline':
        defaultInitialColumns = ['base','']
        fileMode = 'ab' #append
        if len(optionFiles) > 0:
            if 'orig' in optionFiles[0]:
                fileMode = 'wb' #start a new file when the first option is the orig option.
    elif kindOfSelect == 'measure':
        defaultInitialColumns = ['measure','']
        fileMode = 'ab' #append
    # if no files provided just return immediately
    if len(optionFiles) == 0:
        return "no selection"
    # get the currenting national weighting for the specific building and climate
    curWeighting = getWeighting(bldgCode,cityCode)
    # if any files were provided, read the full result spreadsheet file and find the selected baseline and previous measures site and source results
    selBaseSiteEne = 0.9999e99 # flag value meaning not found
    selBaseSourceEne = 0.9999e99
    selMeasSiteEne = 0.9999e99
    selMeasSourceEne = 0.9999e99
    minSiteEne = 0.9999e99 #minimum amoung the options
    minSourceEne = 0.9999e99
    selBaseTimeNotASH55SumWint = 0.9999e99
    selBaseTimeSetPtNotMetOccCool = 0.9999e99
    selBaseTimeSetPtNotMetOccHeat = 0.9999e99
    selBaseNetCondArea = 0.9999e99
    indexRecordType = 0
    indexTotalSiteEnergy = 0
    indexTotalSourceEnergy = 0
    indexNetCondArea = 0
    indexTimeNotASH55SumWint = 0
    indexTimeSetPtNotMetOccCool = 0
    indexTimeSetPtNotMetOccHeat = 0
    headerRowFromFileString = ''
    # if the full results file exists already, read it and pull out the site and source energy as well as the header row
    # use for the selected baseline and last selected measure
    if os.path.exists(fullResultsFileName):
        with open(fullResultsFileName, 'rb') as f:
            rowCnt = 0
            reader = csv.reader(f)
            for row in reader:
                rowCnt = rowCnt + 1
                if rowCnt == 1: #header row
                    headerRowFromFile = row
                    headerRowFromFileString = '--'.join(headerRowFromFile)
                    if 'recordType' in row:
                        indexRecordType = row.index('recordType')
                    if 'TotalSiteEnergy' in row:
                        indexTotalSiteEnergy = row.index('TotalSiteEnergy')
                    if 'TotalSourceEnergy' in row:
                        indexTotalSourceEnergy = row.index('TotalSourceEnergy')
                    if 'NetCondAreaABUPS' in row:
                        indexNetCondArea = row.index('NetCondAreaABUPS')
                    if 'TimeNotASH55SumWint' in row:
                        indexTimeNotASH55SumWint = row.index('TimeNotASH55SumWint')
                    if 'TimeSetPtNotMetOccCool' in row:
                        indexTimeSetPtNotMetOccCool = row.index('TimeSetPtNotMetOccCool')
                    if 'TimeSetPtNotMetOccHeat' in row:
                        indexTimeSetPtNotMetOccHeat = row.index('TimeSetPtNotMetOccHeat')
                else:
                    if len(row) > 0:
                        if row[indexRecordType] == 'base': #this should happen multiple times so the last option should be taken
                            selBaseSiteEneStr = row[indexTotalSiteEnergy]
                            if is_number(selBaseSiteEneStr):
                                selBaseSiteEne = float(selBaseSiteEneStr)
                            selBaseSourceEneStr = row[indexTotalSourceEnergy]
                            if is_number(selBaseSourceEneStr):
                                selBaseSourceEne = float(selBaseSourceEneStr)
                            selBaseTimeNotASH55SumWintStr = row[indexTimeNotASH55SumWint]
                            if is_number(selBaseTimeNotASH55SumWintStr):
                                selBaseTimeNotASH55SumWint = float(selBaseTimeNotASH55SumWintStr)
                            selBaseTimeSetPtNotMetOccCoolStr = row[indexTimeSetPtNotMetOccCool]
                            if is_number(selBaseTimeSetPtNotMetOccCoolStr):
                                selBaseTimeSetPtNotMetOccCool = float(selBaseTimeSetPtNotMetOccCoolStr)
                            selBaseTimeSetPtNotMetOccHeatStr = row[indexTimeSetPtNotMetOccHeat]
                            if is_number(selBaseTimeSetPtNotMetOccHeatStr):
                                selBaseTimeSetPtNotMetOccHeat = float(selBaseTimeSetPtNotMetOccHeatStr)
                            selBaseNetCondAreaStr = row[indexNetCondArea]
                            if is_number(selBaseNetCondAreaStr):
                                selBaseNetCondArea = float(selBaseNetCondAreaStr)
                        elif row[indexRecordType] == 'select': #this should happen multiple times while the last option should be the lowest - double check if it is before taking it
                            curMeasSiteEneStr = row[indexTotalSiteEnergy]
                            if is_number(curMeasSiteEneStr):
                                curMeasSiteEne = float(curMeasSiteEneStr)
                            curMeasSourceEneStr = row[indexTotalSourceEnergy]
                            if is_number(curMeasSourceEneStr):
                                curMeasSourceEne = float(curMeasSourceEneStr)
                            if curMeasSiteEne < selMeasSiteEne:
                                selMeasSiteEne = curMeasSiteEne
                                minSiteEne = curMeasSiteEne
                                selMeasSourceEne = curMeasSourceEne
                                minSourceEne =curMeasSourceEne
                            curMeasTimeNotASH55SumWintStr = row[indexTimeNotASH55SumWint]
                            if is_number(curMeasTimeNotASH55SumWintStr):
                                curMeasTimeNotASH55SumWint = float(curMeasTimeNotASH55SumWintStr)
                            curMeasTimeSetPtNotMetOccCoolStr = row[indexTimeSetPtNotMetOccCool]
                            if is_number(curMeasTimeSetPtNotMetOccCoolStr):
                                curMeasTimeSetPtNotMetOccCool = float(curMeasTimeSetPtNotMetOccCoolStr)
                            curMeasTimeSetPtNotMetOccHeatStr = row[indexTimeSetPtNotMetOccHeat]
                            if is_number(curMeasTimeSetPtNotMetOccHeatStr):
                                curMeasTimeSetPtNotMetOccHeat = float(curMeasTimeSetPtNotMetOccHeatStr)
    # now write to the same file
    with open(fullResultsFileName, fileMode) as outFile:
        fullResultWrite = csv.writer(outFile,dialect = 'excel')
        newMinFound = False
        for optionFile in optionFiles:
            optionPath,optionFileBase = os.path.split(optionFile)
            fileRoot,fileExt = os.path.splitext(optionFileBase)
            fileNamePieces = fileRoot.split("-")
            # example name of file: Hospital-Chicago-0012-DAYLT-DA02_DayLite.idf
            if len(fileNamePieces) == 5:
                bldgCode, cityCode, counter, measureCode, optionCode = fileNamePieces
            elif len(fileNamePieces) == 4:
                bldgCode, cityCode, counter, measureCode = fileNamePieces
                optionCode = ''
            else:
                print "Error in finding the file name pieces in selectOption: ", optionFile
            compName = socket.gethostname()
            optionFileDesc = [bldgCode, cityCode, counter, measureCode, optionCode, compName ,optionPath, optionFileBase]
            # now pull the values out of the individual XML CSV files
            xmlcsvFile =  makeXMLCSVoutputfile(optionFile)
            if os.path.exists(xmlcsvFile):
                with open(xmlcsvFile, 'rb') as f:
                    reader = csv.reader(f)
                    rowCnt = 0
                    for row in reader:
                        rowCnt = rowCnt + 1
                        if rowCnt == 1:
                            combinedHeader = []
                            combinedHeader.extend(initialColumnHeaders)
                            combinedHeader.extend(optionFileDescHeaders)
                            combinedHeader.extend(computedColumnHeaders)
                            combinedHeader.extend(row)
                                    #header row
                            combinedHeaderString = '--'.join(combinedHeader)
                            if headerRowFromFileString:
                                if combinedHeaderString != headerRowFromFileString:
                                    fullResultWrite.writerow(["ERROR", "Header rows do not match "] + optionFileDescHeaders + computedColumnHeaders + row)
                            else:
                                fullResultWrite.writerow(combinedHeader) #write the header row if writing new file
                                headerRowFromFileString = combinedHeaderString
                                if 'recordType' in row:
                                    indexRecordType = row.index('recordType')
                                if 'TotalSiteEnergy' in row:
                                    indexTotalSiteEnergy = row.index('TotalSiteEnergy')
                                if 'TotalSourceEnergy' in row:
                                    indexTotalSourceEnergy = row.index('TotalSourceEnergy')
                                if 'NetCondAreaABUPS' in row:
                                    indexNetCondArea = row.index('NetCondAreaABUPS')
                                if 'TimeNotASH55SumWint' in row:
                                    indexTimeNotASH55SumWint = row.index('TimeNotASH55SumWint')
                                if 'TimeSetPtNotMetOccCool' in row:
                                    indexTimeSetPtNotMetOccCool = row.index('TimeSetPtNotMetOccCool')
                                if 'TimeSetPtNotMetOccHeat' in row:
                                    indexTimeSetPtNotMetOccHeat = row.index('TimeSetPtNotMetOccHeat')
                        elif rowCnt == 2:
                            blankComputed = [''] * len(computedColumnHeaders)
                            combinedRecord = []
                            combinedRecord.extend(defaultInitialColumns)
                            combinedRecord.extend(optionFileDesc)
                            combinedRecord.extend(blankComputed)
                            combinedRecord.extend(row)
                            if kindOfSelect == 'measure':
                                # extract the values needed for either a measure
                                curSiteEne = combinedRecord[indexTotalSiteEnergy]
                                curSourceEne = combinedRecord[indexTotalSourceEnergy]
                                curTimeNotASH55SumWint = combinedRecord[indexTimeNotASH55SumWint]
                                curTimeSetPtNotMetOccHeat = combinedRecord[indexTimeSetPtNotMetOccHeat]
                                curTimeSetPtNotMetOccCool = combinedRecord[indexTimeSetPtNotMetOccCool]
                                # site
                                if is_number(curSiteEne):
                                    curSiteEneValue = float(curSiteEne)
                                else:
                                    curSiteEneValue = 0.9999e99
                                siteEnergyChange = curSiteEneValue - selBaseSiteEne
                                if selBaseSiteEne != 0.0:
                                    incCumPercSiteEnergy = (selMeasSiteEne - curSiteEneValue) / selBaseSiteEne
                                    percSiteEnergySave =  (selBaseSiteEne - curSiteEneValue) / selBaseSiteEne
                                else:
                                    incCumPercSiteEnergy = 0.9999e99
                                    percSiteEnergySave = 0.9999e99
                                if selMeasSiteEne != 0.0:
                                    incIndPercSiteEnergy = (selMeasSiteEne - curSiteEneValue) / selMeasSiteEne
                                else:
                                    incIndPercSiteEnergy = 0.9999e99
                                # source
                                if is_number(curSourceEne):
                                    curSourceEneValue = float(curSourceEne)
                                else:
                                    curSourceEneValue = 0.9999e99
                                sourceEnergyChange = curSourceEneValue - selBaseSourceEne
                                if selBaseSourceEne != 0.0:
                                    incCumPercSourceEnergy = (selMeasSourceEne - curSourceEneValue) / selBaseSourceEne
                                    percSourceEnergySave = (selBaseSourceEne - curSourceEneValue) / selBaseSourceEne
                                else:
                                    incCumPercSourceEnergy = 0.9999e99
                                    percSourceEnergySave = 0.9999e99
                                if selMeasSourceEne != 0.0:
                                    incIndPercSourceEnergy = (selMeasSourceEne - curSourceEneValue) / selMeasSourceEne
                                else:
                                    incIndPercSourceEnergy = 0.9999e99
                                # EUI
                                if selBaseNetCondArea != 0.0:
                                    siteEUI = curSiteEneValue / selBaseNetCondArea
                                    siteEUIchange = siteEnergyChange / selBaseNetCondArea
                                    sourceEUI = curSourceEneValue / selBaseNetCondArea
                                    sourceEUIchange = sourceEnergyChange / selBaseNetCondArea
                                # Times
                                if is_number(curTimeNotASH55SumWint):
                                    timeNotASH55SumWintChange = float(curTimeNotASH55SumWint) - selBaseTimeNotASH55SumWint
                                else:
                                    timeNotASH55SumWintChange = 0.9999e99
                                if is_number(curTimeSetPtNotMetOccHeat):
                                    timeSetPtNotMetOccHeatChange = float(curTimeSetPtNotMetOccHeat) - selBaseTimeSetPtNotMetOccHeat
                                else:
                                    timeSetPtNotMetOccHeatChange = 0.9999e99
                                if is_number(curTimeSetPtNotMetOccCool):
                                    timeSetPtNotMetOccCoolChange = float(curTimeSetPtNotMetOccCool) - selBaseTimeSetPtNotMetOccCool
                                else:
                                    timeSetPtNotMetOccCoolChange = 0.9999e99
                                computedVals = [curSiteEneValue,siteEnergyChange,percSiteEnergySave,incCumPercSiteEnergy,incIndPercSiteEnergy,
                                                siteEUI, siteEUIchange,
                                                curSourceEneValue,sourceEnergyChange,percSourceEnergySave,incCumPercSourceEnergy,incIndPercSourceEnergy,
                                                sourceEUI, sourceEUIchange,
                                                curTimeNotASH55SumWint,timeNotASH55SumWintChange,
                                                curTimeSetPtNotMetOccHeat,timeSetPtNotMetOccHeatChange,
                                                curTimeSetPtNotMetOccCool,timeSetPtNotMetOccCoolChange]
                                combinedRecord = []
                                combinedRecord.extend(defaultInitialColumns)
                                combinedRecord.extend(optionFileDesc)
                                combinedRecord.extend(computedVals)
                                combinedRecord.extend(row)
                                fullResultWrite.writerow(combinedRecord)
                                if curSiteEneValue < minSiteEne:
                                    minSiteEne = curSiteEneValue
                                    savedRecord = combinedRecord
                                    newMinFound = True
                                    newMinFile = optionFile
                            else:
                                #curSiteEne = row[indexTotalSiteEnergy]
                                #curSourceEne = row[indexTotalSourceEnergy]
                                #curTimeNotASH55SumWint = row[indexTimeNotASH55SumWint]
                                #curTimeSetPtNotMetOccHeat = row[indexTimeSetPtNotMetOccHeat]
                                #curTimeSetPtNotMetOccCool = row[indexTimeSetPtNotMetOccCool]
                                #echoedVals = [curSiteEne,'','','','',
                                #                '', '',
                                #                curSourceEne,'','','','',
                                #                '', '',
                                #                curTimeNotASH55SumWint,'',
                                #                curTimeSetPtNotMetOccHeat,'',
                                #                curTimeSetPtNotMetOccCool,'']
                                #combinedRecord = []
                                #combinedRecord.extend(defaultInitialColumns)
                                #combinedRecord.extend(optionFileDesc)
                                #combinedRecord.extend(echoedVals)
                                #combinedRecord.extend(row)
                                fullResultWrite.writerow(combinedRecord) # for baseline and utility rows just write it out directly with no computations
                        else:
                            fullResultWrite.writerow(["ERROR", "Extra rows found in file: " + xmlcsvFile]+ optionFileDescHeaders + computedColumnHeaders + row)
            else:
                fullResultWrite.writerow(["ERROR", "Option file does not exist: " + xmlcsvFile] + optionFileDescHeaders )
        if newMinFound and 'ignore' not in optionFile: #never select the special 'ignore' case that is used for DA05
            savedRecord[0] = 'select'
            fullResultWrite.writerow(savedRecord)
        else:
            newMinFile = "no selection"
    # create the select only file by scanning the full results file and getting rid of lines with "measure"
    with open(selectResultsFileName, 'wb') as selFile:
        with open(fullResultsFileName, 'rb') as fullFile:
            lines = fullFile.readlines()
            for line in lines:
                if line[0:4] != 'meas':
                    selFile.write(line)
    return newMinFile

def makeXMLoutputFileName(idfFileName):
    idfFileRoot,idfFileExt = os.path.splitext(idfFileName)
    xmlFileName = idfFileRoot + "Table.xml"
    return xmlFileName

def makeXMLCSVoutputfile(idfFileName):
    idfFileRoot,idfFileExt = os.path.splitext(idfFileName)
    xmlcsvFileName = idfFileRoot + "TableXml.csv"
    return xmlcsvFileName

def makeERRfileName(idfFileName):
    idfFileRoot,idfFileExt = os.path.splitext(idfFileName)
    errFileName = idfFileRoot + ".err"
    return errFileName

def fixXMLfile(xmlFileName):
    #return #ignore this routine for now
    newFileName = xmlFileName + 'new'
    if os.path.exists(xmlFileName):
        with open(xmlFileName, 'r') as inFile:
            with open(newFileName, 'w') as outFile:
                for line in inFile:
    # the following line does not work because char(176) appears as '\xb0' instead of degree symbol
    #                line.replace(chr(176),'&deg;') #fix degree symbol in XML file ?
                    if chr(176) in line:
                        outLine = ''
                        for c in line:
                            if ord(c) != 176:
                                outLine = outLine + c
    #                        else:
    #                            outLine = outLine +'&deg;'
                        line = outLine
                    outFile.write(line)
        os.remove(xmlFileName)
        os.rename(newFileName,xmlFileName)


def deleteExtraOutputFiles(idfFileName):
    idfFileRoot,idfFileExt = os.path.splitext(idfFileName)
    listOfFileEnding = ['.Audit',
                        '.bnd',
                        '.dxf',
                        '.eso',
                        '.mdd',
                        '.mtd',
                        '.mtr',
                        '.rdd',
                        '.rvaudit',
                        '.shd',
                        '.svg',
                        '.edd',
                        'meter.csv',
                        'Zsz.csv',
                        'Ssz.csv']
    if 'DA05_DyLtFix_ignorePre' not in idfFileName: #don't delete the files needed to generate the schedule file
        listOfFileEnding.append('csv')
    if deleteExtraFiles:
        for fileEnd in listOfFileEnding:
            fileToDelete = idfFileRoot + fileEnd
            if os.path.exists(fileToDelete):
                os.remove(fileToDelete)

def runSimulation(idfFileName,weatherFileName):
    idfFileRoot,idfFileExt = os.path.splitext(idfFileName)
    epwFileRoot,epwFileExt = os.path.splitext(weatherFileName)
    os.system('title {}'.format(idfFileRoot))
    if os.path.exists(idfFileName):
        print idfFileRoot
        print epwFileRoot
        arg = "c:\EnergyPlusV8-3-0\RunEPlus.bat " + idfFileRoot + " " + epwFileRoot
        print arg
        subprocess.call(arg)
        #check if XML file is created and if not, pause for a few seconds and then rerun the simulation
        xmlFileName = makeXMLoutputFileName(idfFileName)
        if os.path.isfile(xmlFileName):
            print "XML FILE FOUND: ", xmlFileName
            completedSimulations.append(xmlFileName)
            deleteExtraOutputFiles(idfFileName)
        else:
            print "XML FILE MISSING, RETRYING: ", xmlFileName
            time.sleep(10)
            subprocess.call(arg)
            if os.path.isfile(xmlFileName):
                completedSimulations.append(xmlFileName)
                deleteExtraOutputFiles(idfFileName)

def runBldgCity(bldgCode,cityCode,doRunSim):
    curWorkDirWithPath = os.getcwd()
    #                                   ASHRAE90.1_OfficeMedium_STD2013_Chicago.idf
    oldFileName = os.path.join(libpath,"ASHRAE90.1_{}_STD2013_{}.idf".format(bldgCode, cityCode))
    errorSummaryFileName = os.path.join(curWorkDirWithPath, '{}-{}-ErrSummary.txt'.format(bldgCode,cityCode))
    # delete summary error and results files
    if os.path.exists(errorSummaryFileName):
        os.remove(errorSummaryFileName)
    fullResultsFileName = '{}-{}-fullResults.csv'.format(bldgCode,cityCode)
    if os.path.exists(fullResultsFileName):
        os.remove(fullResultsFileName)
    selectResultsFileName = '{}-{}-selectResults.csv'.format(bldgCode,cityCode)
    if os.path.exists(selectResultsFileName):
        os.remove(selectResultsFileName)
    counter = 1
    newFileName = ''
    print oldFileName
    if os.path.exists(oldFileName):
        # baseline simulations are modifications to the baseline that are done in series to understand the impact of each one
        # and the final version with all modifications is used as the baseline for all measure simulations
        baselineFiles = []
        for baselineCode in baselineCodes:
            if baselineCode in notApplicable.keys():
                curNotApplicable = notApplicable[baselineCode]
            else:
                curNotApplicable = []
            if bldgCode not in curNotApplicable:
                newFileName = os.path.join(curWorkDirWithPath,"{}-{}-{:04d}-BASE-{}.idf".format(bldgCode, cityCode, counter, baselineCode))
                if baselineCode == 'orig':
                    origBaseFileName = newFileName
                xmlFileName = makeXMLoutputFileName(newFileName)
                baselineFiles.append(newFileName)
                xmlFileNameNoPath  = os.path.basename(xmlFileName)
                csvExtractFileName = makeXMLCSVoutputfile(newFileName)
                if xmlFileNameNoPath not in completedSimulations:
                    createSpecificBaseline(oldFileName, newFileName, bldgCode, cityCode, baselineCode)
                    if doRunSim:
                        runSimulation(newFileName,cityWthrCodes[cityCode])
                        fixXMLfile(xmlFileName)
                        epXML2CSV.epXML2CSV(['epXML2csv',csvExtractFileName,'extractMain.xtr',xmlFileNameNoPath])
                        reportNewErrMsgs(oldFileName,newFileName,errorSummaryFileName)
                oldFileName = newFileName
                counter = counter + 1
            else:
                print "NOT APPLICABLE: ", baselineCode, bldgCode
        toss = selectOption('baseline', bldgCode, cityCode, baselineFiles)
        # measure modifications are cumulative and if it saves energy it is used as the start of the next measure
        for measOptCode in measOptCodes:
            originalOldFileName = oldFileName
            measureCode, optionCodes = measOptCode
            optionFiles = []
            for optionCode in optionCodes:
                # do not simulate combinations of measure and building that are not applicable
                if measureCode in notApplicable.keys():
                    curNotApplicable = notApplicable[measureCode]
                elif optionCode in notApplicable.keys():
                    curNotApplicable = notApplicable[optionCode]
                else:
                    curNotApplicable = []
                if bldgCode not in curNotApplicable and (bldgCode,cityCode,measureCode,optionCode) not in combinationNotApplicable:
                    if optionCode:
                        newFileName = os.path.join(curWorkDirWithPath,"{}-{}-{:04d}-{}-{}.idf".format(bldgCode, cityCode, counter, measureCode, optionCode))
                    else:
                        newFileName = os.path.join(curWorkDirWithPath,"{}-{}-{:04d}-{}.idf".format(bldgCode, cityCode, counter, measureCode))
                    optionFiles.append(newFileName)
                    xmlFileName = makeXMLoutputFileName(newFileName)
                    xmlFileNameNoPath  = os.path.basename(xmlFileName)
                    csvExtractFileName = makeXMLCSVoutputfile(newFileName)
                    if xmlFileNameNoPath not in completedSimulations:
                        createSpecificMeasure(oldFileName, newFileName, bldgCode, cityCode, measureCode, optionCode)
                        if doRunSim:
                            runSimulation(newFileName,cityWthrCodes[cityCode]) #runs simulation, extract results, log file as completed, zip files
                            fixXMLfile(xmlFileName)
                            epXML2CSV.epXML2CSV(['epXML2csv',csvExtractFileName,'extractMain.xtr',xmlFileNameNoPath])
                            reportNewErrMsgs(oldFileName,newFileName,errorSummaryFileName)
                            if measureCode == 'DA05_DyLtFix_ignorePre': #run post processing needed to convert map.csv into lighting schedule csv
                                postDA05_DyLtFix_ignorePre(newFileName, bldgCode, cityCode)
                    counter = counter + 1
                else:
                    print "NOT APPLICABLE: ", bldgCode,cityCode,measureCode,optionCode
            if doSimulations:
                lowestOption = selectOption('measure', bldgCode, cityCode, optionFiles)
                if lowestOption != 'no selection' and os.path.exists(lowestOption):
                    oldFileName = lowestOption
                else:
                    oldFileName = originalOldFileName
            else: #for debugging only
                if len(optionFiles) >= 1 and 'ignore' not in newFileName:
                    oldFileName = newFileName #just use last file for now

def runSuite():
    #figure out the current directory and use for name of assignment text file
    curWorkDirWithPath = os.getcwd()
    curWorkFolder  = os.path.basename(curWorkDirWithPath)
    #open local assignment text file containing list of city/building combinations
    curAssignFileWithPath = os.path.join(curWorkDirWithPath, curWorkFolder + '-assignment.txt')
    with open(curAssignFileWithPath) as f:
        content = [line.strip() for line in f]
        for line in content:
            if len(line) > 0:
                if line[0] != '#':
                    curBldg, curCity = line.split(',')
                    curBldg = curBldg.strip()
                    curCity = curCity.strip()
                    if curCity in cityWthrCodes.keys() and curBldg in bldgCodes:
                        runBldgCity(curBldg,curCity,doSimulations)

# ==================================================== END OF SIMULATION MANAGEMENT =========================


if __name__ == "__main__":
    # if command line arguments are given, it is being run from runFromFTP.py which manages the city and building combinations
    IDF.setiddname(idddest + iddfile)
    commandLineArgs = sys.argv
    print commandLineArgs
    if len(commandLineArgs) > 1: #more than just the name of the script
        curBldg = commandLineArgs[1]
        curCity = commandLineArgs[2]
        completedSimulations = glob.glob("*.xml") #returns list of all XML files
        runBldgCity(curBldg,curCity,doSimulations)
    else:
        shutil.copyfile(iddsrc + iddfile,idddest + iddfile)
        completedSimulations = glob.glob("*.xml") #returns list of all XML files
        print completedSimulations
        runSuite()

