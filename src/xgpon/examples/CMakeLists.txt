build_lib_example(
  NAME xgpon-dba-udp-example
  SOURCE_FILES
    xgpon-dba-udp-example.cc
  LIBRARIES_TO_LINK
    ${libxgpon}
    ${libpoint-to-point}
    ${libinternet}
    ${libapplications}
    ${libflow-monitor}
)
