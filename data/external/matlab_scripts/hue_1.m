clear all; close all;
filename='mid_1.csv';
sheet='mid_1';
xRange='A4:A198003';
x=xlsread(filename,sheet,xRange);
%--
d = seconds(1e-3);
win = hamming(100,'periodic');
%X=stft(x,d,'Window',win,'OverlapLength',98,'FFTLength',128);
X=stft(x,d,'Window',win,'OverlapLength',100,'FFTLength',128);