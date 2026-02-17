function[transferlist] = transfer(cellsize,dist)
transferlist = zeros(4,4);
diacut = (((1.41*cellsize)-dist)/2)/1.41;
straightcut = (cellsize-dist)/2;
transferlist(1,1) = 0;            %diagonal 1
transferlist(1,2) = cellsize;   %diagonal 1
transferlist(1,3) = cellsize;   %diagonal 1
transferlist(1,4) = 0;            %diagonal 1

transferlist(2,1) = cellsize;   %diagonal 2
transferlist(2,2) = cellsize;   %diagonal 2
transferlist(2,3) = 0;            %diagonal 2
transferlist(2,4) = 0;            %diagonal 2

transferlist(3,1) = 0;                      %vertical 1
transferlist(3,2) = cellsize;               %vertical 1
transferlist(3,3) = 0;                      %vertical 1
transferlist(3,4) = 0;                      %vertical 1

transferlist(4,1) = cellsize;         %horizontal 1
transferlist(4,2) = 0;                %horizontal 1
transferlist(4,3) = 0;                %horizontal 1
transferlist(4,4) = 0;                %horizontal 1
