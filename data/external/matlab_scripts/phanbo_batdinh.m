close all;
% xanh_batdinh = [88.5620938 98.22760904 91.21843824 98.13205285 97.12043635];
% chin_batdinh = [82.56422124 81.80407578 82.00738819 81.90373771 81.94299726];
% qua_chin_batdinh = [89.0594867 81.96807877 87.1949441 87.79772982 91.09210023];
load('batdinh3_7.mat','dobatdinh');
% for i=1:25
%     xanh_batdinh(i) = dobatdinh(1,i);
%     qua_chin_batdinh(i) = dobatdinh(2,i);
% end;
xanh_batdinh = dobatdinh(1,:);
qua_chin_batdinh = dobatdinh(2,:);
%--
dai_ve=[30 40 0 30];
subplot(2,1,1);hist(xanh_batdinh); title('Phan bo do bat dinh cua pho, truong hop sau rieng xanh'); axis(dai_ve); grid on;
subplot(2,1,2);hist(qua_chin_batdinh); title('Phan bo do bat dinh cua pho, truong hop sau rieng da chin'); axis(dai_ve); grid on;
