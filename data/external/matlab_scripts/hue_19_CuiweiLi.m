clear all; close all;
% WT
lo_pass = [0.125; 0.375; 0.375; 0.125];
hi_pass = [0.125; 0.375; -0.375; -0.125];
% mo file unripe, mid, ripe
filename_unripe='xanh.csv'; sheet_unripe='xanh'; 
filename_ripe='ripe.csv'; sheet_ripe='ripe';
batdau_phai = '4';
ketthuc_phai = '192003';
dem=1;
for k='B':'P'
    batdau_trai = k;
    batdau = strcat(batdau_trai,batdau_phai);
    ketthuc= strcat(batdau_trai,ketthuc_phai);
    xRange=strcat(batdau,':',ketthuc);
    %
    x_unripe=xlsread(filename_unripe,sheet_unripe, xRange);
    x_ripe=xlsread(filename_ripe,sheet_ripe, xRange);
    % WT va ve pho cho unripe 
    [x_unripe1,cD1] = dwt(x_unripe,lo_pass,hi_pass);
    [x_unripe2,cD2] = dwt(x_unripe1,lo_pass,hi_pass);
    [pxx_unripe2,f_unripe2] = ve_pho_2(x_unripe2);
    % WT va ve pho cho ripe 
    [x_ripe1,cD1] = dwt(x_ripe,lo_pass,hi_pass);
    [x_ripe2,cD2] = dwt(x_ripe1,lo_pass,hi_pass);
    [pxx_ripe2,f_ripe2] = ve_pho_2(x_ripe2);
    % tinh do bat dinh
    batdinh_xanh = 2*log2(var(pxx_unripe2));
    batdinh_chin = 2*log2(var(pxx_ripe2));
    dobatdinh(1,dem) = batdinh_xanh; 
    dobatdinh(2,dem) = batdinh_chin; 
    dem=dem+1;
end; 
dai_ve=[30 40 0 30];
subplot(2,1,1);hist(dobatdinh(1,:)); title('Phan bo do bat dinh cua pho, truong hop sau rieng xanh'); axis(dai_ve); grid on;
subplot(2,1,2);hist(dobatdinh(2,:)); title('Phan bo do bat dinh cua pho, truong hop sau rieng da chin'); axis(dai_ve); grid on;


