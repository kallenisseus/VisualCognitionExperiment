function [newendpt] = newend(origin,endpoint,cellsize)


% angleline = atan((origin(1,1)-endpoint(1,1))/(origin(1,2)-endpoint(1,2)));
% a = sign(((origin(1,1)-endpoint(1,1))/(origin(1,2)-endpoint(1,2))));
% endpoint(1,1) = origin(1,1)-dist*sin(angleline);
% endoint(1,2) = origin(1,2)-dist*cos(angleline);
cellsize = cellsize + .05; %to avoid aveareging errors
vec = endpoint - origin;
d = sqrt(vec*vec');
vec = vec ./ d;

newendpt = origin+(cellsize.*vec);


% if a == 0 %if vertical or horizontal
%     if (origin(1,2)-endpoint(1,2) == 0 %horizontal
%         
%     endpoint(1,1) = origin(1,1)-dist*sin(angleline);
% endoint(1,2) = origin(1,2)-dist*cos(angleline);
