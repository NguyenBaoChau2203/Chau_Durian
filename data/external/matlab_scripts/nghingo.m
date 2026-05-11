clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange_unripe='A4:A192003';
x_unripe=xlsread(filename_unripe,sheet_unripe, xRange_unripe);
% ripe
filename_ripe='ripe.csv'; sheet_ripe='ripe'; xRange_ripe='A4:A192003';
x_ripe=xlsread(filename_ripe,sheet_ripe, xRange_ripe);
e = x_unripe - x_ripe;
%--
subplot(3,1,1); plot(x_unripe); title(' tin hieu goc, sau rieng xanh ');
% --
subplot(3,1,2); plot(x_ripe); title(' tin hieu goc, sau rieng chin ');
figure,
plot(e); title(' sai so tin hieu goc, sau rieng xanh -chin ');