clear all; close all;
%---
[LoD1,HiD1] = wfilters('db1');
figure,
subplot(1,2,1); stem(LoD1); title('Low pass filter with db1');
subplot(1,2,2); stem(HiD1); title('Low pass filter with db1');
sum(LoD1)
sum(HiD1)
%---
[LoD4,HiD4] = wfilters('db4');
figure,
subplot(1,2,1); stem(LoD4); title('Low pass filter with db4');
subplot(1,2,2); stem(HiD4); title('Low pass filter with db4');
sum(LoD4)
sum(HiD4)
