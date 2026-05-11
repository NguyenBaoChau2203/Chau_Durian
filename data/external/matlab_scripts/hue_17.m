clear all; close all;
% WT
filename_unripe='un_ripe_2.csv'; sheet_unripe='un_ripe_2'; 
filename_ripe='ripe.csv'; sheet_ripe='ripe';
batdau_phai = '4';
ketthuc_phai = '192003';
lo_pass = [0.125; 0.375; 0.375; 0.125];
hi_pass = [0.125; 0.375; -0.375; -0.125];
%---
dem=1;
for k='B':'Z'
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
    [x_unripe3,cD3] = dwt(x_unripe2,lo_pass,hi_pass);
    [pxx_unripe2,f_unripe2] = ve_pho_2(x_unripe3);
    % WT va ve pho cho ripe 
    [x_ripe1,cD1] = dwt(x_ripe,lo_pass,hi_pass);
    [x_ripe2,cD2] = dwt(x_ripe1,lo_pass,hi_pass);
    [x_ripe3,cD3] = dwt(x_ripe2,lo_pass,hi_pass);
    [pxx_ripe2,f_ripe2] = ve_pho_2(x_ripe3);
    % tinh do bat dinh
    batdinh_xanh = log2(var(pxx_unripe2));
    batdinh_chinqua = log2(var(pxx_ripe2));
    dobatdinh(1,dem) = batdinh_xanh; 
    dobatdinh(2,dem) = batdinh_chinqua;
    dem=dem+1;
end; 
%---
dem=26;
for k='A':'N'
    batdau_trai = strcat('A',k);
    batdau = strcat(batdau_trai,batdau_phai);
    ketthuc= strcat(batdau_trai,ketthuc_phai);
    xRange=strcat(batdau,':',ketthuc);
    %
    x_unripe=xlsread(filename_unripe,sheet_unripe, xRange);
    x_ripe=xlsread(filename_ripe,sheet_ripe, xRange);
    % WT va ve pho cho unripe 
    [x_unripe1,cD1] = dwt(x_unripe,lo_pass,hi_pass);
    [x_unripe2,cD2] = dwt(x_unripe1,lo_pass,hi_pass);
    [x_unripe3,cD3] = dwt(x_unripe2,lo_pass,hi_pass);
    [pxx_unripe2,f_unripe2] = ve_pho_2(x_unripe3);
    % WT va ve pho cho ripe 
    [x_ripe1,cD1] = dwt(x_ripe,lo_pass,hi_pass);
    [x_ripe2,cD2] = dwt(x_ripe1,lo_pass,hi_pass);
    [x_ripe3,cD3] = dwt(x_ripe2,lo_pass,hi_pass);
    [pxx_ripe2,f_ripe2] = ve_pho_2(x_ripe3);
    % tinh do bat dinh
    batdinh_xanh = log2(var(pxx_unripe2));
    batdinh_chinqua = log2(var(pxx_ripe2));
    dobatdinh(1,dem) = batdinh_xanh; 
    dobatdinh(2,dem) = batdinh_chinqua;
    dem=dem+1;
end; 

%--
save('batdinh5_7.mat','dobatdinh');

