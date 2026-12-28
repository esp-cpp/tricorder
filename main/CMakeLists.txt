# Keep local effects outside the source and release assets. ESP-IDF generates
# the embedded symbol names from the basename, independent of the folder.
set(TRICORDER_AUDIO_DIR "" CACHE PATH "Optional local WAV overrides")
set(cues "")
foreach(cue boot tick save back alarm scan playback transport)
    if(TRICORDER_AUDIO_DIR AND EXISTS "${TRICORDER_AUDIO_DIR}/${cue}.wav")
        list(APPEND cues "${TRICORDER_AUDIO_DIR}/${cue}.wav")
    else()
        list(APPEND cues "${CMAKE_CURRENT_LIST_DIR}/${cue}.wav")
    endif()
endforeach()

idf_component_register(SRC_DIRS "." INCLUDE_DIRS "." PRIV_REQUIRES esp_wifi nvs_flash esp_driver_gpio esp_driver_spi esp_event esp_netif esp_hw_support
                       EMBED_FILES ${cues})
