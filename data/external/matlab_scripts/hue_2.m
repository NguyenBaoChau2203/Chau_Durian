clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange_unripe='A4:A192003';
[P_unripe,f_unripe] = ve_pho(filename_unripe,sheet_unripe,xRange_unripe);
% mid
filename_mid='mid_1.csv'; sheet_mid='mid_1'; xRange_mid='A4:A192003';
[P_mid,f_mid] = ve_pho(filename_mid,sheet_mid,xRange_mid);
% ripe
filename_ripe='ripe.csv'; sheet_ripe='ripe'; xRange_ripe='A4:A192003';
[P_ripe,f_ripe] = ve_pho(filename_ripe,sheet_ripe,xRange_ripe);
% plot
subplot(3,1,1); plot(f_unripe,pow2db(P_unripe)); xlabel('Tan so (Hz)');ylabel('Pho cong suat (dB)');title('Pho cong suat_xanh')
subplot(3,1,2); plot(f_mid,pow2db(P_mid)); xlabel('Tan so (Hz)');ylabel('Pho cong suat (dB)');title('Pho cong suat_chin vua')
subplot(3,1,3); plot(f_ripe,pow2db(P_ripe)); xlabel('Tan so (Hz)');ylabel('Pho cong suat (dB)');title('Pho cong suat_chin')
P_main_unripe=P_unripe(1:80);
P_main_ripe=P_ripe(1:80);
R = corrcoef(P_main_unripe,P_main_ripe);
figure,
plot(P_unripe-P_ripe);
figure,
plot(P_main_unripe-P_main_ripe);
figure,
subplot(1,2,1);plot(P_main_unripe);
subplot(1,2,2);plot(P_main_ripe);