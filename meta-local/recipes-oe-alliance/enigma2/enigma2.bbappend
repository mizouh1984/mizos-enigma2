# Permanent SWIG 4.3+ compatibility fix for MizOS 1.0 Lite
do_compile:prepend() {
    I_FILE="${S}/lib/python/enigma_python.i"
    if [ -f "$I_FILE" ] && ! grep -q 'define t_output_helper' "$I_FILE"; then
        tmp_i="${I_FILE}.mizos_tmp"
        printf '%%{\n#ifndef t_output_helper\n#define t_output_helper(res, obj) SWIG_Python_AppendOutput((res), (obj), 1)\n#endif\n%%}\n\n' > "$tmp_i"
        cat "$I_FILE" >> "$tmp_i"
        mv "$tmp_i" "$I_FILE"
    fi
}
