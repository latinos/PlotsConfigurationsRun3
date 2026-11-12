
### JHUGen needed for analysis (in mkshapesRDF directory)

 git clone https://github.com/JHUGen/JHUGenMela.git JHUGenMELA
 cd JHUGenMELA; git checkout -b from-v242 v2.4.2 ;
 - MELA/setup.sh : add el9_amd64_gcc12 for gcc13
 - MELA/src/ : cp files from ~dmoran/public/MELA-gcc13/src/
 source setup.sh -j 12 ;

### Higgs R5 XS/Sys, small changes for ZH/ggZH

 cp THU/HiggsXSection.py ../../utils/data/lhc-hxswg-YR5/

### Compile the configuration folder

    mkShapesRDF -c 1

### Run the analysis

    mkShapesRDF -o 0 -f . -b 1 -q testmatch

Check jobs status:

    mkShapesRDF -o 1 -f .

Resubmit failed jobs:

    mkShapesRDF -o 1 -f . -r 1		 		

    -r:
    1 resubmit finished jobs with errors
    2 resubmit running jobs

### Merge rootfiles

    mkShapesRDF -o 2 -f .
	 
### EFT/AC

    python ../../python/ACCheck.py ACconfig.py
    python ../../python/EFTAna.py EFTconfig.py


