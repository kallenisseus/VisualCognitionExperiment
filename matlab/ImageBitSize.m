T = char ('boot'); %('boot','cat','fish','pear','penguin','rabbit','revolver','squirrel','bottle','gecko','helicopter','helmet','owl','sailboat','swan','turtle','hat','flower','seahorse','duck');
Truename = cellstr(T);
Truename = rot90(Truename);

for jum = 1:length(Truename) %number of different stimuli
    name = char(Truename(jum));
    stimfile = ['C:\Documents and Settings\linush\Mina dokument\MATLAB\PrototypeCorner\stims\psycho\Short3line\new20080406\','100',name,'.bmp'];
    im = imread(stimfile);
    im = cat(3,im,im,im); %transform grayscale image to rgb (8bit => 24 bit)
    %imshow(im);
    savehere = ['C:\Documents and Settings\linush\Mina dokument\MATLAB\PrototypeCorner\stims\psycho\Short3line\new20080406\','100',name,'.bmp'];
    imwrite(im,savehere);
end