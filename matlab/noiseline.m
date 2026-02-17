function[xline,yline] = noiseline(corner,i,q,cellsize)
corner (1,1) = corner(1,1) + i*cellsize;    
corner (1,3) = corner(1,3) + i*cellsize;    
corner (1,2) = cellsize-corner(1,2) + q*cellsize;    
corner (1,4) = cellsize-corner(1,4) + q*cellsize;    

xline = zeros(2,1);
yline = zeros(2,1);
xline(1,1) = corner(1,1);
xline(2,1) = corner(1,3); 
yline(1,1) = corner(1,2); %turn right side up, does it work?
yline(2,1) = corner(1,4); %turn right side up