function [pxx,f] = ve_pho(filename,sheet,xRange)
    x=xlsread(filename,sheet,xRange);
    %--
    [pxx,f] = pspectrum(x);
end

