clear all; close all;
% un_ripe
filename_unripe='un_ripe.csv'; sheet_unripe='un_ripe'; xRange_unripe='A192003:A198003';
[P_unripe,f_unripe] = ve_pho(filename_unripe,sheet_unripe,xRange_unripe);
% mid
filename_mid='mid_1.csv'; sheet_mid='mid_1'; xRange_mid='B192003:B198003';
[P_mid,f_mid] = ve_pho(filename_mid,sheet_mid,xRange_mid);
% ripe
filename_ripe='ripe.csv'; sheet_ripe='ripe'; xRange_ripe='C192003:C198003';
[P_ripe,f_ripe] = ve_pho(filename_ripe,sheet_ripe,xRange_ripe);
% plot
subplot(3,1,1); plot(f_unripe,pow2db(P_unripe)); xlabel('Tan so (Hz)');ylabel('Pho cong suat (dB)');title('Sau rieng xanh')
subplot(3,1,2); plot(f_mid,pow2db(P_mid)); xlabel('Tan so (Hz)');ylabel('Pho cong suat (dB)');title('Sau rieng chin')
subplot(3,1,3); plot(f_ripe,pow2db(P_ripe)); xlabel('Tan so (Hz)');ylabel('Pho cong suat (dB)');title('Sau rieng chin qua')
R = corrcoef(P_unripe,P_ripe);