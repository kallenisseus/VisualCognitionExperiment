function[Cornerline] = CornerLineCoordinates(newprototype,dist,cellsize);
Cornerline = zeros(4);
%dist = dist / 2; %assignment of half-segments
diacut = (((1.41*cellsize)-dist)/2)/1.41;
straightcut = (cellsize-dist)/2;

if newprototype == 1
    Cornerline(1) = 0+diacut;          %diagonal 1
    Cornerline(2) = 0+diacut;      
    Cornerline(3) = round(cellsize/2);      
    Cornerline(4) = round(cellsize/2);            
end
if newprototype == 2
    Cornerline(1) = round(cellsize/2);    %diagonal 2
    Cornerline(2) = round(cellsize/2); 
    Cornerline(3) = cellsize-diacut;   
    Cornerline(4) = cellsize-diacut;             
end
if newprototype == 3
    Cornerline(1) = 0+diacut;          %diagonal 3
    Cornerline(2) = cellsize-diacut;   
    Cornerline(3) = round(cellsize/2);            
    Cornerline(4) = round(cellsize/2);            
end
if newprototype == 4
    Cornerline(1) = round(cellsize/2);    %diagonal 4
    Cornerline(2) = round(cellsize/2);   
    Cornerline(3) = cellsize-diacut;            
    Cornerline(4) = 0+diacut;            
end

if newprototype == 5
    Cornerline(1) = 0+ straightcut;             %horizontal 1
    Cornerline(2) = round(cellsize/2);                      
    Cornerline(3) = round(cellsize/2);                 
    Cornerline(4) = round(cellsize/2);                      
end
if newprototype == 6
    Cornerline(1) = round(cellsize/2);    %horizontal 2
    Cornerline(2) = round(cellsize/2);                      
    Cornerline(3) = cellsize-straightcut;                   
    Cornerline(4) = round(cellsize/2);                      
end
if newprototype == 7
    Cornerline(1) = round(cellsize/2);      %vertical 1
    Cornerline(2) = 0+ straightcut;        
    Cornerline(3) = round(cellsize/2);                      
    Cornerline(4) = round(cellsize/2);                 
end
if newprototype == 8
    Cornerline(1) = round(cellsize/2);    %vertical 2
    Cornerline(2) = round(cellsize/2);      
    Cornerline(3) = round(cellsize/2);                      
    Cornerline(4) = cellsize-straightcut;              
end


% transferlist = zeros(4,4);
% diacut = (((1.41*cellsize)-dist)/2)/1.41;
% straightcut = (cellsize-dist)/2;
% transferlist(1,1) = 0+diacut;            %diagonal 1
% transferlist(1,2) = (cellsize-diacut);   %diagonal 1
% transferlist(1,3) = (cellsize-diacut);   %diagonal 1
% transferlist(1,4) = 0+diacut;            %diagonal 1
% 
% transferlist(2,1) = (cellsize-diacut);   %diagonal 2
% transferlist(2,2) = (cellsize-diacut);   %diagonal 2
% transferlist(2,3) = 0+diacut;            %diagonal 2
% transferlist(2,4) = 0+diacut;            %diagonal 2
% 
% transferlist(3,1) = 0;                      %vertical 1
% transferlist(3,2) = (cellsize-straightcut); %vertical 1
% transferlist(3,3) = 0;                      %vertical 1
% transferlist(3,4) = 0+straightcut;          %vertical 1
% 
% transferlist(4,1) = (cellsize-straightcut);        %horizontal 1
% transferlist(4,2) = 0;                      %horizontal 1
% transferlist(4,3) = 0+straightcut;                 %horizontal 1
% transferlist(4,4) = 0;                      %horizontal 1
%     