function [r,iline] = reg(pointlist)
stop = length(pointlist(:,1));
avry = mean(pointlist(1:stop,2));
avrx = mean(pointlist(1:stop,1));
xstart = pointlist(1,1); %min(pointlist(:,1)); probably not good estimate of starting point
xstop = pointlist(stop,1); %max(pointlist(:,1)); probably not good estimate of ending point
co = 0;
ss = 0;
iline = zeros(1,4);
for p = 1:stop
    co = co + (pointlist(p,2)-avry)*(pointlist(p,1)-avrx);
    ss = ss + (pointlist(p,1)-avrx)^2; 
end
b = co / ss; %b = slope
k = avry-b*avrx; % k = intercept
r = corrcoef(pointlist(1:stop,2),pointlist(1:stop,1)); 

if abs(co) > 0
    iline(1) = xstart;
    iline(2) = pointlist(1,2); %b*xstart + k;
    iline(3) = xstop;
    iline(4) = b*xstop + k;
else
%if (co == 0) | (xstart == xstop) | (iline(2) == iline(4)) %Vertical or Horizontal 
    iline(1) = xstart;
    iline(2) = pointlist(1,2); %min(pointlist(:,2));
    iline(3) = xstop;
    iline(4) = max(pointlist(:,2));
    r = 1; 
end