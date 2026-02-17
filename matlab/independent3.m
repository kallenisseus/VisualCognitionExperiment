function [Original,Reassign] = independent(linelist,cellsize,xlength,ylength,t,prototypelist,dist)
%standardize edglets
Original = zeros(t,4);
Reassign = zeros(t,2);
xside = xlength/cellsize;
yside = ylength/cellsize;
Occupied = zeros(xside,yside);
b = 0;
%normalize the corner to Original, corner to cell center
[transferlist] = transfer3(cellsize,dist);
for p = 1:t
    b = b + 1;
    prototypelist(p);
    Reassign(b,1) = min(fix(linelist(p,1)/cellsize)*cellsize, fix(linelist(p,3)/cellsize)*cellsize);
    Reassign(b,2) = min(fix(linelist(p,2)/cellsize)*cellsize, fix(linelist(p,4)/cellsize)*cellsize);
    
    if prototypelist(p) == 0
        kuk = 1;
    end
    Original(b,1) = transferlist(prototypelist(p),1); %linelist(p-1,1)-Reassign(b,1);
    Original(b,2) = transferlist(prototypelist(p),2); %linelist(p-1,2)-Reassign(b,2);   
    
    Original(b,3) = transferlist(prototypelist(p),3); %-transferlist(prototypelist(p),1);
    Original(b,4) = transferlist(prototypelist(p),4); %-transferlist(prototypelist(p),2);
end
