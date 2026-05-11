clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange_unripe='A4:A192003';
x=xlsread(filename_unripe,sheet_unripe, xRange_unripe);
lo_pass = [0.125; 0.375; 0.375; 0.125];
hi_pass = [0.125; 0.375; -0.375; -0.125];
[x1,cD1] = dwt(x,lo_pass,hi_pass);
figure,
subplot(3,1,1); plot(x); title(' tin hieu goc ');
subplot(3,1,2); plot(x1); title(' Dac trung ');
subplot(3,1,3); plot(cD1); title(' cD ');
%
[x2,cD2] = dwt(x1,lo_pass,hi_pass);
figure,
subplot(3,1,1); plot(x); title(' tin hieu goc ');
subplot(3,1,2); plot(x2); title(' Dac trung ');
subplot(3,1,3); plot(cD2); title(' cD ');
%
[x3,cD3] = dwt(x2,lo_pass,hi_pass);
figure,
subplot(3,1,1); plot(x); title(' tin hieu goc ');
subplot(3,1,2); plot(x3); title(' Dac trung ');
subplot(3,1,3); plot(cD3); title(' cD ');