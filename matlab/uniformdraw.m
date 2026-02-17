uniformdraw(Cornermatrix, Occupied, xlength, ylength, cellsize, dist, nlevel)
%Draw noiselines, uniform distribution over prototypes
for i = 1:(xlength/cellsize)-1
    for q = 1:(ylength/cellsize)-1;
        if Occupied(i,q) == 0;
            blip = rand(1);
            if blip > 0%1-nlevel
                corner = zeros(1,4);
                flip = 1+round(rand(1)*(22));
                for d=1:8 %(8-1)
                    for f = 1:8
                        
                            if Cornermatrix(d,f) == flip %random draw of corner
                               newprototype = d;
                               [Cornerline] = CornerLineCoordinates(newprototype,dist,cellsize);
                               xline = zeros(2,1);
                               yline = zeros(2,1);
                               xline(1,1) = i*cellsize+Cornerline(1);
                               xline(2,1) = i*cellsize+Cornerline(3);
                               yline(1,1) = (q)*cellsize+(cellsize-Cornerline(2)); %turn right side up
                               yline(2,1) = (q)*cellsize+(cellsize-Cornerline(4)); %turn right side up
                               line(xline,yline,'LineWidth',2,'color',[0 0 0]);
                               %%%%
                               newprototype = f;
                               [Cornerline] = CornerLineCoordinates(newprototype,dist,cellsize);
                               xline = zeros(2,1);
                               yline = zeros(2,1);
                               xline(1,1) = i*cellsize+Cornerline(1);
                               xline(2,1) = i*cellsize+Cornerline(3);
                               yline(1,1) = (q)*cellsize+(cellsize-Cornerline(2)); %turn right side up
                               yline(2,1) = (q)*cellsize+(cellsize-Cornerline(4)); %turn right side up
                               line(xline,yline,'LineWidth',2,'color',[0 0 0]);    
                               Occupied(i,q) = 2; 
                            end
                       
                    end 
                end           
            end
        end
    end
end