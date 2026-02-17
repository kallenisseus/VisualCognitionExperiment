function[corner] =  cassign(prototype, cell,prototypeX)
%determine which quadrant line is in
%Diagonal 1
if prototype == 1
    if (cell(1) < cell(3))
        corner = 3;
    else
        if (cell(1) == cell(3))& (cell(2) > cell(4)) %prototypeX == 2
            corner = 3;
        else
            corner = 4;
        end
    end    
end
%Diagonal 2
if prototype == 2
    if (cell(2) < cell(4))
        corner = 1;
    else
        if (cell(1) < cell(3)) 
            corner = 1;
        else
            corner = 2;
        end
    end    
end
%Horizontal
if prototype == 4
    if cell(1) < cell(3)
        corner = 5;
    else
        if (prototypeX == 2) & (cell(1) == cell(3))
            corner = 5;
        else
            corner = 6;
        end
    end  
end
%Vertical
if prototype == 3
    if (cell(2) < cell(4)) 
        corner = 7;
    else
        if (cell(1) == cell(3)) & (prototypeX == 2)
            corner = 7;
        else
            corner = 8;
        end
    end  
end