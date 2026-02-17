function[Cornerlist,Cornermatrix] = CornAss(Reassign,prototypelist,t)
%create cornermatrix
Cornerlist = zeros(length(Reassign),2);
OrgCell = zeros(length(Reassign),4);
CornProt = zeros(length(Reassign),2);
p = 0; %s23 legal prototypes, but matrix will contain additionally 5 illegal prototypes
Cornermatrix = zeros(8,8);
%construct corner prototype assignment matrix
%delete 5 special illegal cases
Cornermatrix(7,4) = 100;
Cornermatrix(4,7) = 100;
Cornermatrix(6,2) = 100;
Cornermatrix(2,6) = 100;
Cornermatrix(6,8) = 100;
Cornermatrix(8,6) = 100;
Cornermatrix(8,2) = 100;
Cornermatrix(2,8) = 100;
Cornermatrix(5,3) = 100;
Cornermatrix(3,5) = 100;
for i=1:8 %(8-1)
    for q = i:8
        if q > i
            if Cornermatrix(i,q) ~= 100 %dont include illegal special cases
                p = p + 1;
                Cornermatrix(i,q) = p;
                Cornermatrix(q,i) = p; %same prototype, regardless of entry order
            end
        end
    end 
end

%create corner cell-pair list
for p = 1:length(Reassign)
    if p == 1 %wrap around case
        OrgCell(p,1) = Reassign(t,1);
        OrgCell(p,2) = Reassign(t,2); 
        CornProt(p,1) = prototypelist(t);
    else
        OrgCell(p,1) = Reassign(p-1,1);
        OrgCell(p,2) = Reassign(p-1,2); 
        CornProt(p,1) = prototypelist(p-1);
    end
    OrgCell(p,3) = Reassign(p,1);
    OrgCell(p,4) = Reassign(p,2); 
    CornProt(p,2) = prototypelist(p);
end

for i = 1:length(Reassign)
    cell = zeros(4);
    prototype = CornProt(i,1);
    prototypeX = CornProt(i,2);
    cell(1:4) = OrgCell(i,1:4);
    %
    [corner] =  cassign(prototype, cell,prototypeX);
    Cornerlist(i,1) = corner;
    
    cell = zeros(4);
    prototype = CornProt(i,2);
    prototypeX = CornProt(i,1);
    %change cellorder to use cassign 
    cell(3:4) = OrgCell(i,1:2);
    cell(1) = OrgCell(i,3);
    cell(2) = OrgCell(i,4);
    [corner] =  cassign(prototype, cell,prototypeX);
    Cornerlist(i,2) = corner;
end
    
    