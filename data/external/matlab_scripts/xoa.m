clear all; close all;
xRange='A4:A192003'
batdau_phai = '4';
ketthuc_phai = '192003';
for k='b':'z'
    batdau_trai = k;
    batdau = strcat(batdau_trai,batdau_phai);
    ketthuc= strcat(batdau_trai,ketthuc_phai);
end;
    