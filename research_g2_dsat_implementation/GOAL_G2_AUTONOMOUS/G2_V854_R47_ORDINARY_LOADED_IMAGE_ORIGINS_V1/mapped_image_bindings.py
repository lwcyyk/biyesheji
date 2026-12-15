"""Read-only mapped-image comparison reused from the protected V806 bootstrap."""

import ctypes
import os

_boot_kernel = None
_boot_file_info = None


def require_boot(condition,label):
    if not condition:
        raise ValueError(label)


def boot_kernel_library():
    global _boot_kernel
    if _boot_kernel is None:
        _boot_kernel=ctypes.WinDLL(r'C:\Windows\System32\kernel32.dll',use_last_error=True)
    return _boot_kernel


def boot_file_id_function():
    global _boot_file_info
    if _boot_file_info is None:
        _boot_file_info=boot_kernel_library().GetFileInformationByHandleEx
        _boot_file_info.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_void_p,ctypes.c_uint32]
        _boot_file_info.restype=ctypes.c_int
    return _boot_file_info


def bind_boot_image_backings(module_handles,images,plan,ntdll):
    library=boot_kernel_library()
    HANDLE=ctypes.c_void_p
    DWORD=ctypes.c_uint32
    pointer=ctypes.c_void_p

    def function(module,name,result,*arguments):
        value=getattr(module,name)
        value.restype,value.argtypes=result,arguments
        return value

    open_file=function(library,'CreateFileW',HANDLE,ctypes.c_wchar_p,DWORD,DWORD,pointer,DWORD,DWORD,HANDLE)
    make_map=function(library,'CreateFileMappingW',HANDLE,HANDLE,pointer,DWORD,DWORD,DWORD,ctypes.c_wchar_p)
    view_file=function(library,'MapViewOfFile',pointer,HANDLE,DWORD,DWORD,DWORD,ctypes.c_size_t)
    compare=function(ntdll,'NtAreMappedFilesTheSame',ctypes.c_long,pointer,pointer)
    unmap=function(library,'UnmapViewOfFile',ctypes.c_int,pointer)
    close=function(library,'CloseHandle',ctypes.c_int,HANDLE)
    query=boot_file_id_function()
    counts={}
    requests=0
    peak_objects=0

    def call(api,*args,read=0):
        nonlocal requests
        counts[api.__name__]=counts.get(api.__name__,0)+1
        requests+=read
        return api(*args)

    def facts(handle):
        file_info,std=(ctypes.c_ubyte*24)(),(ctypes.c_ubyte*24)()
        require_boot(call(query,handle,18,ctypes.byref(file_info),24,read=24),'BOOT_MAPPED_FILE_ID')
        require_boot(call(query,handle,1,ctypes.byref(std),24,read=24),'BOOT_MAPPED_FILE_STANDARD')
        identity=bytes(file_info)
        shape=bytes(std)
        links=int.from_bytes(shape[16:20],'little')
        require_boot(links>0 and not any(shape[20:22]),'BOOT_MAPPED_FILE_SHAPE')
        return (f'{int.from_bytes(identity[:8],"little"):016x}'+identity[8:].hex(),
                int.from_bytes(shape[8:16],'little',signed=True))

    catalogue={os.path.normcase(os.path.normpath(row['path'])):row for row in plan['runtime_sources']}
    rows=[]
    for base,path in zip(module_handles,images,strict=True):
        known=catalogue[os.path.normcase(os.path.normpath(path))]
        original=call(open_file,path,0x80020080,1,None,3,0x00200000,None)
        require_boot(original and original!=ctypes.c_void_p(-1).value,'BOOT_MAPPED_ORIGINAL_OPEN:'+path)
        peak_objects=max(peak_objects,1)
        try:
            before=facts(original)
            require_boot(before==(known['identity'],known['bytes']) and before[1]>0,
                         'BOOT_MAPPED_CATALOGUE_FILE_ID_OR_LENGTH:'+path)
            section=call(make_map,original,None,2,0,0,None)
            require_boot(section,'BOOT_MAPPED_SECTION:'+path)
            peak_objects=max(peak_objects,2)
            try:
                width=min(4096,before[1])
                window=call(view_file,section,4,0,0,width)
                require_boot(window,'BOOT_MAPPED_READ_WINDOW:'+path)
                try:
                    status=call(compare,base,window)
                    require_boot(status==0,'BOOT_MAPPED_BACKING_UNCONFIRMED:'+path+':'+str(status))
                finally:
                    require_boot(call(unmap,window),'BOOT_MAPPED_UNMAP_UNCONFIRMED:'+path)
            finally:
                require_boot(call(close,section),'BOOT_MAPPED_SECTION_CLOSE_UNCONFIRMED:'+path)
            require_boot(facts(original)==before,'BOOT_MAPPED_ORIGINAL_CHANGED:'+path)
        finally:
            require_boot(call(close,original),'BOOT_MAPPED_FILE_CLOSE_UNCONFIRMED:'+path)
        rows.append({'path':path,'identity':before[0],'bytes':before[1],'same_ntstatus':status,
                     'mapped_window_bytes':width,'file_and_section_closed':True})
    return {'objects':rows,'selected_native_calls':sum(counts.values()),'api_calls':counts,
            'metadata_requested_bytes':requests,'peak_query_and_section_handles':peak_objects,
            'scope':'Live image and checked data view refer to the same observed backing object.'}
