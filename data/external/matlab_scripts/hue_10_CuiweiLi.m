clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange='A4:A192003';
x_unripe=xlsread(filename_unripe,sheet_unripe, xRange);
% ripe
filename_ripe='ripe.csv'; sheet_ripe='ripe'; 
x_ripe=xlsread(filename_ripe,sheet_ripe, xRange);
%-- mid
filename_mid='mid_1.csv'; sheet_mid='mid_1';
x_mid=xlsread(filename_mid,sheet_mid, xRange);
%--
lo_pass = [0.125; 0.375; 0.375; 0.125];
hi_pass = [0.125; 0.375; -0.375; -0.125];
% tach dac trung sau rieng xanh
[x_unripe1,cD1] = dwt(x_unripe,lo_pass,hi_pass);
%
[x_unripe2,cD2] = dwt(x_unripe1,lo_pass,hi_pass);
figure,
subplot(3,1,1); plot(x_unripe); title(' tin hieu goc, sau rieng xanh ');
subplot(3,1,2); plot(x_unripe2); title(' Dac trung, sau rieng xanh ');
subplot(3,1,3); plot(cD2); title(' cD ');
% --
% tach dac trung sau rieng chin
[x_ripe1,cD1] = dwt(x_ripe,lo_pass,hi_pass);
%
[x_ripe2,cD2] = dwt(x_ripe1,lo_pass,hi_pass);
figure,
subplot(3,1,1); plot(x_ripe); title(' tin hieu goc, sau rieng chin ');
subplot(3,1,2); plot(x_ripe2); title(' Dac trung, sau rieng chin ');
subplot(3,1,3); plot(cD2); title(' cD ');
% tach dac trung sau rieng giua
[x_mid1,cD1] = dwt(x_mid,lo_pass,hi_pass);
%
[x_mid2,cD2] = dwt(x_mid1,lo_pass,hi_pass);
figure,
subplot(3,1,1); plot(x_mid); title(' tin hieu goc, sau rieng giua ');
subplot(3,1,2); plot(x_mid2); title(' Dac trung, sau rieng giua ');
subplot(3,1,3); plot(cD2); title(' cD ');
% ---- pho
[pxx_unripe2,f_unripe2] = ve_pho_2(x_unripe2);
[pxx_ripe2,f_ripe2] = ve_pho_2(x_ripe2);
[pxx_mid2,f_mid2] = ve_pho_2(x_mid2);
figure,
subplot(3,1,1); plot(f_unripe2,pow2db(pxx_unripe2)); title('Pho tieng vo sau rieng xanh');
subplot(3,1,2); plot(f_mid2,pow2db(pxx_mid2)); title('Pho tieng vo sau rieng giua');
subplot(3,1,3); plot(f_ripe2,pow2db(pxx_ripe2)); title('Pho tieng vo sau rieng chin');
batdinh_xanh = 2*log2(var(pxx_unripe2));
batdinh_giua = 2*log2(var(pxx_mid2));
batdinh_chin = 2*log2(var(pxx_ripe2));
dobatdinh = [batdinh_xanh; batdinh_giua; batdinh_chin];

