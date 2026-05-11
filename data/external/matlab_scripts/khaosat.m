clear all; close all;
xanh = xlsread('dobatdinh.xlsx',1,'B1:Z1');
giua = xlsread('dobatdinh.xlsx',1,'B2:Z2');
chin = xlsread('dobatdinh.xlsx',1,'B3:Z3');
% min(xanh)
% min(giua)
% min(chin)
% max(xanh)
% max(giua)
% max(chin)
subplot(1,3,1); plot(xanh); title('bat dinh cua sau rieng xanh'); grid on; axis([0 30 40 50]);
subplot(1,3,2); plot(giua); title('bat dinh cua sau rieng giua'); grid on; axis([0 30 40 50]);
subplot(1,3,3); plot(chin); title('bat dinh cua sau rieng chin'); grid on; axis([0 30 40 50]);