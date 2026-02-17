%% Fragmented Stimulus Generator
% Generates visual stimuli for perceptual experiments
% Creates fragmented animal images with controlled noise levels
% Original: ~2009, Updated: 2026 (minimal fixes only)

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% CONFIGURATION - EDIT THESE SETTINGS
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

% === FILE PATHS ===
% Input directory (where your .bmp stimulus files are located)
INPUT_PATH = 'C:\Users\kalle\Skrivbord\kontor\plugg\Visuellkog\FragImageMFiles';

% Output directory (where generated stimuli will be saved)
OUTPUT_PATH = 'C:\Users\kalle\Skrivbord\kontor\plugg\Visuellkog\psytest\Output';

% === SIGNAL-TO-NOISE RATIO SETTINGS ===
% Which SNR levels to process (1-5)
% 1 = 25% signal/75% noise
% 2 = 55% signal/45% noise  
% 3 = 65% signal/35% noise
% 4 = 100% signal/0% noise (pure signal, no noise)
% 5 = 95% signal/5% noise
SNR_LEVELS_TO_PROCESS = 1:2;  % Change to 1:5 to process all levels

% Custom SNR settings (if you want different values)
% Format: [signal_percentage, noise_proportion]
CUSTOM_SNR = {
    '0',  1;   % Level 1
    '85',  1;   % Level 2
    '100',  0;   % Level 3
};

% === DISPLAY PARAMETERS ===
SCREEN_WIDTH = 800;    % Width in pixels
SCREEN_HEIGHT = 600;   % Height in pixels
CELL_SIZE = 20;        % Size of each grid cell in pixels
LINE_WIDTH = 2;        % Thickness of drawn lines
CORNER_DIST = 16;      % Half-length of corner segments (2*dist = full segment)
WINDOW = CELL_SIZE; 

% === STIMULUS FILES ===
% Input stimulus filenames (without .bmp extension)

% STIM_FILES = {
%     'stim2', 'stim6', 'stim7', 'stim9','duckblock20'
% };
% 
% % Output animal names (used in saved filenames)
% ANIMAL_NAMES = {
%     'cat', 'penguin', 'rabbit', 'squirrel','duck'
% };

% STIM_FILES = {
%     'stim6','duckblock20'
% };
% 
% % Output animal names (used in saved filenames)
% ANIMAL_NAMES = {
%     'penguin','duck'
% };

STIM_FILES = {
    'stim6'
};

% Output animal names (used in saved filenames)
ANIMAL_NAMES = {
    'penguin'
};

% === OUTPUT FILE SETTINGS ===
% Prefix for output files (e.g., '100cat.bmp', '100catOccupied.mat')
USE_SIGNAL_PREFIX = true;  % If false, uses 'stim_' prefix instead

% Number of different random images to generate per stimulus
NUM_IMAGES_PER_STIMULUS = 50;  % Generate 10 different versions of each

% Excel output filename pattern (signal level will be prepended)
EXCEL_FILENAME = 'new3ShortStimulusOverview.xlsx';
EXCEL_SHEETNAME = 'blad1';

%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%
%% END CONFIGURATION - CODE STARTS BELOW
%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%

%% Initialize results matrix
% Columns: [stimID, totalCorners, actualCorners, targetPercent, startX, startY, rangeX, rangeY]
m = zeros(100, 8);

%% Convert cell arrays to old format for compatibility
S = char(STIM_FILES{:});
T = char(ANIMAL_NAMES{:});
Truename = cellstr(T);
Truename = rot90(Truename);
stimuli = cellstr(S);
stimuli = rot90(stimuli);

%% Main processing loop
for jam = SNR_LEVELS_TO_PROCESS
    
    % Set signal and noise parameters from configuration
    signal = CUSTOM_SNR{jam, 1};   % Signal percentage string
    nlevel = CUSTOM_SNR{jam, 2};   % Noise proportion (0.0 to 1.0)

    signalPct  = str2double(signal);
    signalProb = max(0, min(1, signalPct/100));

    
    fprintf('Processing SNR Level %d: %s%% signal, %.0f%% noise\n', ...
            jam, signal, nlevel*100);
    
    %% Process each stimulus
    for jum = 1:length(stimuli)
        
        animalName = ANIMAL_NAMES{jum};
        fprintf('  Stimulus %d/%d: %s (generating %d images)\n', ...
                jum, length(stimuli), animalName, NUM_IMAGES_PER_STIMULUS);
        
        %% Create directory for this stimulus
        % Format: [SIGNAL]signal_[NOISE]noise_[ANIMAL]
        % Example: 65signal_35noise_cat
        noisePercent = round(nlevel * 100);
        dirName = sprintf('%ssignal_%dnoise_%s', signal, noisePercent, animalName);
        stimulusDir = fullfile(OUTPUT_PATH, dirName);
        
        if ~exist(stimulusDir, 'dir')
            mkdir(stimulusDir);
        end
        
        fprintf('    Output directory: %s\n', dirName);
        
        %% Generate multiple random versions
        for imgNum = 1:NUM_IMAGES_PER_STIMULUS
            
            fprintf('      Generating image %d/%d...', imgNum, NUM_IMAGES_PER_STIMULUS);
        
            %% Load and extract contour from image
            name = char(stimuli(jum));
            stimfile = fullfile(INPUT_PATH, [name, '.bmp']);
            
            % Check if file exists
            if ~exist(stimfile, 'file')
                warning('File not found: %s - skipping', stimfile);
                continue;
            end
            
            im = imread(stimfile);
            im2 = mean(im, 3);  % Convert to grayscale
            m1 = max(im2(:));
            m2 = min(im2(:));
            
            % Extract contour at midpoint threshold (no figure created)
            c = contourc(im2, (m1-m2)/2*[1 1]);
            x = c(1,2:end-6);  % X coordinates
            y = c(2,2:end-6);  % Y coordinates

            %% Initialize variables for line extraction
            targetcorners = 0;  % Tracks actual number of target corners drawn
            q = 1;  % Point list index
            t = 0;  % Line count
            r = 1;  % Regression flag
            i = 1;  % Contour point index
            
            % Use display parameters from configuration
            cellsize = CELL_SIZE;
            xlength = SCREEN_WIDTH;
            ylength = SCREEN_HEIGHT;
            len = length(x);
            
            % Initialize grids and lists
            Occupied = zeros(xlength/cellsize, ylength/cellsize);
            PrototypeTargetMatrix = zeros(xlength/cellsize, ylength/cellsize, 2);
            
            % Initialize tracking arrays
            pointlist = zeros(q, 2);
            pointlist(q,1) = x(1);
            pointlist(q,2) = y(1);
            linelist = zeros(t, 4);
            intersection = zeros(t, 2);
            prototypelist = zeros(t, 1);
            cornerlist = zeros(t, 2);
            uni = 0;
            
            %% Create figure window
            set(0, 'Units', 'pixels');
            scnsize = get(0, 'ScreenSize');
            pos1 = [0, 0, scnsize(3), scnsize(4)];
            
            % FIXED: Changed from whitebg(A, [1 1 1]) to setting Color property
            A = figure('Position', pos1, 'Color', [1 1 1], 'Visible', 'off');  % Invisible for speed
            
            hold on
            
            %% Extract line segments from contour
            % Uses sliding window regression to identify straight segments
            window = WINDOW;
            distance = 0;
            dist = CORNER_DIST;  % Half-length of corner segment from config
        
        while i < len
            % Accumulate points until line exceeds tolerance
            while (i <= len) && (distance <= window)
                q = q + 1;
                pointlist(q,1) = x(i);
                pointlist(q,2) = y(i);
                
                % Fit regression line (YOUR ORIGINAL FUNCTION)
                [r,iline] = reg(pointlist);
                
                % Handle gaps in contour data
                if max(abs(iline(1)-iline(3)),abs(iline(2)-iline(4))) > window*2
                    [newendpt] = newend(iline(1:2),iline(3:4),cellsize);
                    iline(3:4) = newendpt;
                    i = i-1;
                end
                
                distance = max(abs(iline(1)-iline(3)),abs(iline(2)-iline(4)));
                i = i + 1;
            end
            
            % Store line segment
            distance = 0;
            q = 1;
            r = 0;
            pointlist = zeros(q,2);
            t = t + 1;
            pointlist(1,1) = iline(3);
            pointlist(1,2) = iline(4);
            linelist(t,:) = round(iline/cellsize)*cellsize;
            intersection(t,1:2) = linelist(t,1:2);
            
            % Assign prototype (YOUR ORIGINAL FUNCTION)
            [proline, direction] = prototype2(linelist(t,1:2), linelist(t,3:4));
            if proline ~= 0
                prototypelist(t) = proline;
            else
                t = t - 1;
            end
        end
        
        %% Close the circuit (connect end to start)
        t = t + 1;
        linelist(t,1:2) = iline(3:4);
        linelist(t,3:4) = linelist(1,1:2);
        linelist(t,:) = round(linelist(t,:)/cellsize)*cellsize;
        intersection(t,1:2) = linelist(t,1:2);
        
        [proline, direction] = prototype2(linelist(t,3:4), linelist(1,1:2));
        if proline ~= 0
            prototypelist(t) = proline;
        else
            t = t - 1;
        end

        %% Process line segments (YOUR ORIGINAL FUNCTION)
        [Original,Reassign] = independent3(linelist,cellsize,xlength,ylength,t,prototypelist,dist);

        %% Determine corner prototypes (YOUR ORIGINAL FUNCTION)
        [Cornerlist,Cornermatrix] = CornAss(Reassign,prototypelist,t);
        
        %% Reposition target at random location
        % Target must be 1 cell within screen border
        
        % Find extent of target
        minix = 1000;
        miniy = 1000;
        maxix = 0;
        maxiy = 0;
        for i = 1:t
            if intersection(i,1) < minix
                minix = intersection(i,1);
            end
            if intersection(i,1) > maxix
                maxix = intersection(i,1);
            end
            if intersection(i,2) < miniy
                miniy = intersection(i,2);
            end
            if intersection(i,2) > maxiy
                maxiy = intersection(i,2);
            end
        end
        
        % Normalize target to origin
        intersection(:,1) = intersection(:,1)-minix;
        intersection(:,2) = intersection(:,2)-miniy;

        % Determine legal positions for target
        Xrange = xlength/cellsize;
        Yrange = ylength/cellsize;
        Xrange = Xrange - ((maxix-minix)/cellsize);
        Yrange = Yrange - ((maxiy-miniy)/cellsize);

        % Reposition to random legal position
        newstartx = 1 + round(rand(1)*(Xrange-2));
        newstartx = newstartx * cellsize;
        intersection(:,1) = intersection(:,1) + newstartx;
        newstarty = 1 + round(rand(1)*(Yrange-2));
        newstarty = newstarty * cellsize;
        intersection(:,2) = intersection(:,2) + newstarty;

        % % Reposition to CENTER of screen
        % % Compute target size (pixels)
        % targetWidth  = maxix - minix;
        % targetHeight = maxiy - miniy;
        % 
        % % Center position (top-left of bounding box)
        % newstartx = (xlength - targetWidth) / 2;
        % newstarty = (ylength - targetHeight) / 2;
        % 
        % % Align to grid
        % newstartx = round(newstartx / cellsize) * cellsize;
        % newstarty = round(newstarty / cellsize) * cellsize;
        % 
        % % Safety clamp (1-cell margin)
        % newstartx = max(cellsize, min(newstartx, xlength - targetWidth - cellsize));
        % newstarty = max(cellsize, min(newstarty, ylength - targetHeight - cellsize));
        % 
        % % Apply position
        % intersection(:,1) = intersection(:,1) + newstartx;
        % intersection(:,2) = intersection(:,2) + newstarty;
        
        %% Draw target corners
        % Each corner drawn based on signal probability
        isTarget = false(t,1);  % remember which target corners were drawn
        q = 0;
        for i = 1:t
            flip = rand(1);
            if flip < signalProb  % Include this corner in target

                isTarget(i) = true;
                
                % Draw first line segment of corner
                xline = zeros(2,1);
                yline = zeros(2,1);
                newprototype = Cornerlist(i,1);
                [Cornerline] = CornerLineCoordinatesNew(newprototype,dist,cellsize);
                xline(1,1) = intersection(i,1)+Cornerline(1);
                xline(2,1) = intersection(i,1)+Cornerline(3);
                yline(1,1) = ylength-(intersection(i,2)+Cornerline(2));
                yline(2,1) = ylength-(intersection(i,2)+Cornerline(4));
                line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [0 0 0]);
                
                % Draw second line segment of corner
                xline = zeros(2,1);
                yline = zeros(2,1);
                newprototype = Cornerlist(i,2);
                [Cornerline] = CornerLineCoordinatesNew(newprototype,dist,cellsize);
                xline(1,1) = intersection(i,1)+Cornerline(1);
                xline(2,1) = intersection(i,1)+Cornerline(3);
                yline(1,1) = ylength-(intersection(i,2)+Cornerline(2));
                yline(2,1) = ylength-(intersection(i,2)+Cornerline(4));
                line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [0 0 0]);
                
                % Mark cell as occupied and save prototype info
                x = round(intersection(i,1)/cellsize);
                y = round(fix((ylength-(intersection(i,2)+Cornerline(2)))/cellsize));
                targetcorners = targetcorners + 1;
                Occupied(x+1,y+1) = 1;
                PrototypeTargetMatrix(x+1,y+1,1) = Cornerlist(i,1);
                PrototypeTargetMatrix(x+1,y+1,2) = Cornerlist(i,2);
            end
        end

        %% Draw noise corners
        % Uses empirical distribution over prototypes from target
        for i = 1:round(xlength/cellsize)
            for q = 1:round(ylength/cellsize)
                if Occupied(i,q) == 0
                    blip = rand(1);
                    if blip < nlevel  % Add noise corner
                        
                        corner = zeros(1,4);
                        flip = 1+round(rand(1)*(t-1));
                        
                        % Draw first segment
                        newprototype = Cornerlist(flip,1);
                        [Cornerline] = CornerLineCoordinatesNew(newprototype,dist,cellsize);
                        xline = zeros(2,1);
                        yline = zeros(2,1);
                        xline(1,1) = (i-1)*cellsize+Cornerline(1);
                        xline(2,1) = (i-1)*cellsize+Cornerline(3);
                        yline(1,1) = (q-1)*cellsize+(cellsize-Cornerline(2));
                        yline(2,1) = (q-1)*cellsize+(cellsize-Cornerline(4));
                        line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [0 0 0]);
                        PrototypeTargetMatrix(i,q,1) = newprototype;
                        
                        % Draw second segment
                        newprototype = Cornerlist(flip,2);
                        [Cornerline] = CornerLineCoordinatesNew(newprototype,dist,cellsize);
                        xline = zeros(2,1);
                        yline = zeros(2,1);
                        xline(1,1) = (i-1)*cellsize+Cornerline(1);
                        xline(2,1) = (i-1)*cellsize+Cornerline(3);
                        yline(1,1) = (q-1)*cellsize+(cellsize-Cornerline(2));
                        yline(2,1) = (q-1)*cellsize+(cellsize-Cornerline(4));
                        line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [0 0 0]);
                        Occupied(i,q) = 2;
                        PrototypeTargetMatrix(i,q,2) = newprototype;
                    end
                end
            end
        end


        %% Finalize figure appearance
        axis([0 SCREEN_WIDTH 0 SCREEN_HEIGHT]);
        axis off;
        box off;

        % FIXED: Removed whitebg(A, [1 1 1]) - already set in figure creation
        colormap([0 0 0; 1 1 1]);
        d = size(A);

        get(gca, 'position');
        set(gca, 'Position', [0 0 1 1]);
        box off;
        
        %% Save stimulus and data files
        % Filename format: animalname1.bmp, animalname2.bmp, etc.
        baseFilename = sprintf('%s%d', animalName, imgNum);


                % ===== FEEDBACK IMAGE: target red, noise black =====
        B = figure('Position', pos1, 'Color', [1 1 1], 'Visible', 'off');
        hold on
        








        % % Draw TARGET in red (same corners as original target)
        % for i = 1:t
        %     if isTarget(i)
        %         % segment 1
        %         newprototype = Cornerlist(i,1);
        %         Cornerline = CornerLineCoordinatesNew(newprototype, dist, cellsize);
        %         xline = [intersection(i,1)+Cornerline(1), intersection(i,1)+Cornerline(3)];
        %         yline = [ylength-(intersection(i,2)+Cornerline(2)), ylength-(intersection(i,2)+Cornerline(4))];
        %         line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [1 0 0]); % RED
        % 
        %         % segment 2
        %         newprototype = Cornerlist(i,2);
        %         Cornerline = CornerLineCoordinatesNew(newprototype, dist, cellsize);
        %         xline = [intersection(i,1)+Cornerline(1), intersection(i,1)+Cornerline(3)];
        %         yline = [ylength-(intersection(i,2)+Cornerline(2)), ylength-(intersection(i,2)+Cornerline(4))];
        %         line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [1 0 0]); % RED
        %     end
        % end
        % 
        % % Draw NOISE in black using Occupied + PrototypeTargetMatrix (already built)
        % for i = 1:round(xlength/cellsize)
        %     for q = 1:round(ylength/cellsize)
        %         if Occupied(i,q) == 2
        %             % segment 1
        %             newprototype = PrototypeTargetMatrix(i,q,1);
        %             Cornerline = CornerLineCoordinatesNew(newprototype, dist, cellsize);
        %             xline = [(i-1)*cellsize+Cornerline(1), (i-1)*cellsize+Cornerline(3)];
        %             yline = [(q-1)*cellsize+(cellsize-Cornerline(2)), (q-1)*cellsize+(cellsize-Cornerline(4))];
        %             line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [0 0 0]); % BLACK
        % 
        %             % segment 2
        %             newprototype = PrototypeTargetMatrix(i,q,2);
        %             Cornerline = CornerLineCoordinatesNew(newprototype, dist, cellsize);
        %             xline = [(i-1)*cellsize+Cornerline(1), (i-1)*cellsize+Cornerline(3)];
        %             yline = [(q-1)*cellsize+(cellsize-Cornerline(2)), (q-1)*cellsize+(cellsize-Cornerline(4))];
        %             line(xline, yline, 'LineWidth', LINE_WIDTH, 'color', [0 0 0]); % BLACK
        %         end
        %     end
        % end
        % 
        % axis([0 SCREEN_WIDTH 0 SCREEN_HEIGHT]);
        % axis off;
        % set(gca, 'Position', [0 0 1 1]);
        % box off;
        % 
        % 
        % 
        % % Save feedback image with same base name + "feedback"
        % feedbackFile = fullfile(stimulusDir, [ baseFilename, 'feedback.bmp']);
        % saveas(B, feedbackFile);
        % 
        % 
        % close(B);
        % 
        % % force exact size (same as original)
        % picF = imread(feedbackFile);
        % picF = imresize(picF, [SCREEN_HEIGHT, SCREEN_WIDTH]);
        % imwrite(picF, feedbackFile); 
        % 
        % 




        
        % Save image
        stimname = fullfile(stimulusDir, [baseFilename, '.bmp']);
        saveas(A, char(stimname));
        
        % Resize to exact dimensions
        pic = imread(stimname);
        pic = imresize(pic, [SCREEN_HEIGHT, SCREEN_WIDTH]);
        imwrite(pic, stimname);

        % Save occupancy map
        % Occupation = fullfile(stimulusDir, [baseFilename, 'Occupied.mat']);
        % save(Occupation, 'Occupied', '-mat');
        % 
        % Save target/noise prototype map
        % TargetNoiseMap = fullfile(stimulusDir, [baseFilename, 'TargetNoiseMap.mat']);
        % save(TargetNoiseMap, 'PrototypeTargetMatrix', '-mat');

        % Calculate actual signal percentage
        targetpercent = targetcorners / t;
        ret = 1;

        %% Store results for spreadsheet (only for first image)
        if imgNum == 1
            m(jum,1) = jum;
            m(jum,2) = t;
            m(jum,3) = targetcorners;
            m(jum,4) = targetpercent;
            m(jum,5) = newstartx;
            m(jum,6) = newstarty;
            m(jum,7) = Xrange;
            m(jum,8) = Yrange;
        end
        
        % Close figure to free memory
        close(A);
        
        fprintf(' Done!\n');
        
        end % End loop for multiple images per stimulus
        
    end % End loop over stimuli
    
    %% Save summary spreadsheet
    % FIXED: Changed from xlswrite to writetable (modern MATLAB)
    header = 'stimulus overview';
    colnames = {'StimulusName','#TotalTargetCorners','#ActualTargetCorners',...
                'Target%','StartX','StartY','LegalXPositions','LegalYPositions'};
    
    % Create table
    T = array2table(m(1:length(stimuli),:), 'VariableNames', colnames);
    
    % Save to Excel in output directory root
    noisePercent = round(nlevel * 100);
    excelFilename = sprintf('%ssignal_%dnoise_%s', signal, noisePercent, EXCEL_FILENAME);
    filename = fullfile(OUTPUT_PATH, excelFilename);
    writetable(T, filename, 'Sheet', EXCEL_SHEETNAME);
    
    fprintf('Saved summary to: %s\n', excelFilename);
    
end % End loop over SNR levels

fprintf('\n=== PROCESSING COMPLETE ===\n');
fprintf('Output location: %s\n', OUTPUT_PATH);
fprintf('Total directories created: %d\n', length(stimuli) * length(SNR_LEVELS_TO_PROCESS));

%% Notes on required helper functions:
% This script requires the following custom functions to be in your path:
% - reg(pointlist) - Linear regression on point list
% - newend(start, end, cellsize) - Adjust endpoint for gaps
% - prototype2(start, end) - Classify line orientation
% - independent3(...) - Process line segments
% - CornAss(Reassign, prototypelist, t) - Assign corner prototypes
% - CornerLineCoordinatesNew(prototype, dist, cellsize) - Get corner coordinates