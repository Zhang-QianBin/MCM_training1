% 读取与 Python 相同的演示数据。按脚本位置定位仓库，避免写死本机路径。
rootDir = fileparts(fileparts(mfilename('fullpath')));
sample = readtable(fullfile(rootDir, 'data', 'sample.csv'));
fprintf('n = %d, mean = %.2f\n', height(sample), mean(sample.value));
