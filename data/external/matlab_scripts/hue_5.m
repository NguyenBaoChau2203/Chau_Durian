clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange_unripe='A4:A192003';
x=xlsread(filename_unripe,sheet_unripe, xRange_unripe);
[cA,cD] = dwt(x,'db4');
[cAA,cDD] = dwt(cA,'db4');
figure,
subplot(1,2,1); plot(x); title(' tin hieu goc');
subplot(1,2,2); plot(cA); title('Dac trung');
%---
x_hat = idwt(cA,zeros(size(cA)),'db4');
figure,
subplot(1,2,1); plot(x); title(' tin hieu goc');
subplot(1,2,2); plot(x_hat); title('x khoi phuc tu dac trung');
figure,
plot(x - x_hat);