"""LoRA cho mô hình MoE với hai hạng khác nhau (QĐ-72): phần chú ý giữ `rank`, mỗi chuyên gia dùng `rank_chuyen_gia`.

mlx-lm 0.32.2 chỉ nhận một hạng cho mọi lớp. Hạng 16 ở cả 128 chuyên gia là 281 triệu tham số, không vừa 32 GB. Theo "LoRA Without Regret"
(Thinking Machines, 2025), hạng mỗi chuyên gia = hạng tổng chia số chuyên gia chạy cho mỗi token (Qwen3 MoE: 16 / 8 = 2).
Bật bằng khóa `rank_chuyen_gia` trong lora_parameters; khóa này được lưu vào adapter_config.json nên lúc nạp lại cũng tự đúng.
  import lora_moe; lora_moe.bat()      trước khi học (mlx_lm.lora) hoặc trước khi nạp (mlx_lm.load)"""


def bat():
    import mlx_lm.lora as ML, mlx_lm.tuner.lora as TL, mlx_lm.tuner.utils as TU
    if getattr(TU, '_vbhc_moe', False): return
    goc = TU.linear_to_lora_layers

    def gan(model, num_layers, config, use_dora=False):
        r = config.get('rank_chuyen_gia')
        if not r: return goc(model, num_layers, config, use_dora)
        cu = TL.LoRASwitchLinear.__dict__['from_base']
        TL.LoRASwitchLinear.from_base = staticmethod(lambda linear, r=8, dropout=0.0, scale=20.0, _r=int(r): cu.__func__(linear, r=_r, dropout=dropout, scale=scale))
        try: return goc(model, num_layers, config, use_dora)
        finally: TL.LoRASwitchLinear.from_base = cu
    TU.linear_to_lora_layers = gan; ML.linear_to_lora_layers = gan; TU._vbhc_moe = True
