clear all; close all;
% un_ripe
filename_unripe='un_ripe_4.csv'; sheet_unripe='un_ripe_4'; xRange_unripe='A4:AX192003';
x=xlsread(filename_unripe,sheet_unripe,xRange_unripe);
[r c]=size(x);
for k=1:c
    TG=x(:,k);
    [pxx,f] = pspectrum(TG);
    P(k,:)=pxx(1:80);
    f_range(k,:)=f(1:80);
end;
un_ripe_4=[P f_range];
save('un_ripe_4.mat','un_ripe_4');