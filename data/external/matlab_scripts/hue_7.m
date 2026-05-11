clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange_unripe='A4:A192003';
x=xlsread(filename_unripe,sheet_unripe, xRange_unripe);
Fs=7418;
%[wt,f,coi] = cwt(x,"bump",Fs);
[cfs,frq] = cwt(x,Fs);
tms = (0:numel(x)-1)/Fs;
surface(tms,frq,abs(cfs));

% plot(cfs);
% figure,
% plot(frq);