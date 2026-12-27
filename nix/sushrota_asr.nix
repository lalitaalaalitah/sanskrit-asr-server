{
  config,
  lib,
  pkgs,
  ...
}:

with lib;

let
  cfg = config.services.sushrotaAsr;

  # Clang 23 turns lifetime-safety suggestions into -Werror in microsoft-gsl tests.
  # microsoft-gsl is header-only, so disable test build/check on Darwin.
  microsoftGslFixed = pkgs.microsoft-gsl.overrideAttrs (old: {
    doCheck = !pkgs.stdenv.hostPlatform.isDarwin;
    cmakeFlags =
      (old.cmakeFlags or [ ])
      ++ lib.optionals pkgs.stdenv.hostPlatform.isDarwin [ "-DGSL_TEST=OFF" ];
  });

  onnxruntimeFixed = pkgs.onnxruntime.override {
    microsoft-gsl = microsoftGslFixed;
    pythonSupport = true;
    inherit (pkgs) python3Packages;
  };

  pythonEnv = pkgs.python3.withPackages (
    ps: with ps; [
      fastapi
      huggingface-hub
      numpy
      (onnxruntime.override { onnxruntime = onnxruntimeFixed; })
      python-multipart
      soundfile
      uvicorn
    ]
  );

  serverBin = pkgs.writeShellScriptBin "sushrota-asr-server" ''
    export PATH="${pkgs.ffmpeg}/bin:$PATH"
    exec "${pythonEnv}/bin/python3" "${cfg.scriptPath}" "$@"
  '';
in
{
  options = {
    services.sushrotaAsr = {
      enable = mkOption {
        type = types.bool;
        default = true;
        description = "Enable local Su-srota Sanskrit ASR OpenAI-compatible server for VoiceInk as a LaunchAgent.";
      };

      backend = mkOption {
        type = types.enum [
          "sushrota"
          "swanada"
        ];
        default = "sushrota";
        description = "ASR backend passed to sanskrit_asr_server.py.";
      };

      host = mkOption {
        type = types.str;
        default = "127.0.0.1";
        description = "Host interface the ASR server listens on.";
      };

      port = mkOption {
        type = types.port;
        default = 8000;
        description = "TCP port the ASR server listens on.";
      };

      label = mkOption {
        type = types.str;
        default = "org.local.sushrota_asr";
        description = "launchd LaunchAgent label.";
      };

      scriptPath = mkOption {
        type = types.str;
        description = "Absolute path to sanskrit_asr_server.py.";
      };

      cacheDir = mkOption {
        type = types.str;
        description = "HF_HOME directory for cached Su-srota ONNX weights (~178 MB).";
      };
    };
  };

  config = mkIf cfg.enable {
    environment.systemPackages = [ serverBin ];

    launchd.user.agents.${cfg.label} = {
      serviceConfig = {
        Label = cfg.label;
        ProgramArguments = [
          "${serverBin}/bin/sushrota-asr-server"
          "--backend"
          cfg.backend
          "--host"
          cfg.host
          "--port"
          (toString cfg.port)
        ];
        EnvironmentVariables = {
          HF_HOME = cfg.cacheDir;
          PATH = "${pkgs.ffmpeg}/bin:/usr/bin:/bin";
        };
        RunAtLoad = true;
        KeepAlive = true;
        StandardOutPath = "/tmp/sushrota_asr.stdout.log";
        StandardErrorPath = "/tmp/sushrota_asr.stderr.log";
      };
    };
  };
}
