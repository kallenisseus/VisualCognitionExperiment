function [proline,direction] = prototype2(origin, endpoint)
%Each line prototype can go in two different directions
proline = 0;
direction = 0;
if (origin(1,1)<endpoint(1,1)) & (origin(1,2)<endpoint(1,2))
    proline = 2;
    direction = 1;
end
%diagonal 2
if (origin(1,1)>endpoint(1,1)) & (origin(1,2)>endpoint(1,2))
    proline = 2;
    direction = 2;
end
%vertical 1
if (origin(1,1)==endpoint(1,1)) & (origin(1,2)<endpoint(1,2))
    proline = 3;
    direction = 1;
end
%vertical 2
if (origin(1,1)==endpoint(1,1)) & (origin(1,2)>endpoint(1,2))
    proline = 3;
    direction = 2;
end
%horizontal 1
if (origin(1,1)<endpoint(1,1)) & (origin(1,2)==endpoint(1,2))
    proline = 4;
    direction = 1;
end
%horizontal 2
if (origin(1,1)>endpoint(1,1)) & (origin(1,2)==endpoint(1,2))
    proline = 4;
    direction = 2;
end
%diagonal 3
if (origin(1,1)<endpoint(1,1)) & (origin(1,2)>endpoint(1,2))
    proline = 1;
    direction = 1;
end
%diagonal 4
if (origin(1,1)>endpoint(1,1)) & (origin(1,2)<endpoint(1,2))
    proline = 1;
    direction = 2;
end

