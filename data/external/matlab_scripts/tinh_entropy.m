function [ KQ ] = tinh_entropy( vector )
    sukien=zeros(1,20);
    [r c]=size(vector);
    for k=1:20
        dem=0;
        for n=1:c
            if vector(1,n)==k
                dem=dem+1;
            end;
        end;
        sukien(1,k)=dem;
    end;

    xacsuat=zeros(1,20);
    loga=zeros(1,20);
    for k=1:20
        xacsuat(1,k)=sukien(k)/20;
        if xacsuat(1,k)==0          % vi khong tinh duoc log2 cua 0
            xacsuat(1,k)=1;
        end;
    end;
    loga=log2(xacsuat);
    KQ=abs(xacsuat*loga');
end

