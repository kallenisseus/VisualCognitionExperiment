%script to adjust bmp size to desired (i.e., 800x600) resolution
%S = char('Boot','bottle','cat','fish','gecko','helicopter','helmet','owl','pear','penguin','rabbit','revolver','sailboat','squirrel','swan','turtle');

%S = char('stim1','stim2','stim3','stim5','stim6','stim7','stim8','stim9','stim10','geckoblock20','helicopterblock20','helmetblock20','owlblock20','sailboatblock20','swanblock20','turtleblock20');
S = ('calibration');
stimuli = cellstr(S);
stimuli = rot90(stimuli);
for jam = 1:1 %10 versions of each stimulus
    for jum = 1:length(stimuli) %number of different stimuli
        name = char(stimuli(jum));
        
        %stimfile = ['C:\Documents and Settings\linush\Mina dokument\MATLAB\PrototypeCorner\stims\StimulusData65\',name,int2str(jam),'.bmp'];
        stimfile = ['C:\Documents and Settings\linush\Mina dokument\MATLAB\PrototypeCorner\stims\psycho\',name,'.bmp']; %,int2str(jam),
        pst = char(stimuli(jum));
        stimname =  ['C:\Documents and Settings\linush\Mina dokument\MATLAB\PrototypeCorner\stims\psycho\',name,'.bmp']; %,int2str(jam),
        %saveas(A,char(stimname));
        pic = imread(stimfile);
        map = ([600 800]);
        pic = imresize(pic, map);
        imshow(pic);
        imwrite(pic,stimname);
    end
end