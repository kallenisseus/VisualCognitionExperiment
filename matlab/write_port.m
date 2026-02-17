function[] = write_port()
loop={
'dio=digitalio(''serial'',''COM1'');'
'out_lines=addline(dio,0:7,0,''out'');'
'data=0;'
'putvalue(dio.line(1:8),data);'
'data=23;'
'putvalue(dio.line(1:8),data);'
};
%rush(loop,2);