function[Cornerline] = CornerLineCoordinates(newprototype,dist,cellsize);
Cornerline = zeros(4);

if newprototype == 1
    Cornerline(1) = 0+dist/1.44;          %diagonal 1
    Cornerline(2) = 0+dist/1.44;      
    Cornerline(3) = round(cellsize/2);      
    Cornerline(4) = round(cellsize/2);            
end
if newprototype == 2
    Cornerline(1) = round(cellsize/2);    %diagonal 2
    Cornerline(2) = round(cellsize/2); 
    Cornerline(3) = (cellsize-dist/1.44); 
    Cornerline(4) = (cellsize-dist/1.44);            
end
if newprototype == 3
    Cornerline(1) = 0+dist/1.44;          %diagonal 3
    Cornerline(2) = (cellsize-dist/1.44);   
    Cornerline(3) = round(cellsize/2);            
    Cornerline(4) = round(cellsize/2);            
end
if newprototype == 4
    Cornerline(1) = round(cellsize/2);    %diagonal 4
    Cornerline(2) = round(cellsize/2);   
    Cornerline(3) = (cellsize-dist/1.44);            
    Cornerline(4) = 0+dist/1.44;            
end

if newprototype == 5
    Cornerline(1) = 0+dist;               %horizontal 1
    Cornerline(2) = round(cellsize/2);                      
    Cornerline(3) = round(cellsize/2);                 
    Cornerline(4) = round(cellsize/2);                      
end
if newprototype == 6
    Cornerline(1) = round(cellsize/2);    %horizontal 2
    Cornerline(2) = round(cellsize/2);                      
    Cornerline(3) = (cellsize-dist);                   
    Cornerline(4) = round(cellsize/2);                      
end
if newprototype == 7
    Cornerline(1) = round(cellsize/2);      %vertical 1
    Cornerline(2) = 0+dist;        
    Cornerline(3) = round(cellsize/2);                      
    Cornerline(4) = round(cellsize/2);                 
end
if newprototype == 8
    Cornerline(1) = round(cellsize/2);    %vertical 2
    Cornerline(2) = round(cellsize/2);      
    Cornerline(3) = round(cellsize/2);                      
    Cornerline(4) = (cellsize-dist);              
end

    