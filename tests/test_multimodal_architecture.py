"""Unit tests for Phase 8: Multimodal architecture scaffolding and tensor shape verification.

NOTE: All tensors used here are synthetic shape-testing fixtures.
They do not represent real cyclone, reanalysis, or satellite data.
"""

import pytest
import torch

from ml.models.encoders.track_encoder import TrackEncoder
from ml.models.encoders.environment_encoder import EnvironmentEncoder
from ml.models.encoders.satellite_encoder import SatelliteEncoder
from ml.models.fusion.multimodal_fusion import MultimodalFusion
from ml.models.temporal.temporal_model import TemporalModelPlaceholder
from ml.models.heads.track_head import TrackPredictionHead
from ml.models.heads.intensity_head import IntensityPredictionHead
from ml.models.multimodal_model import CycloneMultimodalModel


def test_track_encoder_shapes():
    """Verify TrackEncoder produces expected embedding shapes for 2D and 3D inputs."""
    encoder = TrackEncoder(input_dim=4, embed_dim=64)

    # 2D Input: (batch, input_dim)
    x_2d = torch.randn(2, 4)
    out_2d = encoder(x_2d)
    assert out_2d.shape == (2, 64)

    # 3D Sequence Input: (batch, seq_len, input_dim)
    x_3d = torch.randn(2, 5, 4)
    out_3d = encoder(x_3d)
    assert out_3d.shape == (2, 5, 64)


def test_environment_encoder_shapes():
    """Verify EnvironmentEncoder produces expected embedding shapes for 2D and 3D inputs."""
    encoder = EnvironmentEncoder(input_dim=6, embed_dim=64)

    # 2D Input: (batch, input_dim)
    x_2d = torch.randn(2, 6)
    out_2d = encoder(x_2d)
    assert out_2d.shape == (2, 64)

    # 3D Sequence Input: (batch, seq_len, input_dim)
    x_3d = torch.randn(2, 5, 6)
    out_3d = encoder(x_3d)
    assert out_3d.shape == (2, 5, 64)


def test_satellite_encoder_shapes():
    """Verify SatelliteEncoder produces expected embedding shapes for 4D and 5D inputs."""
    encoder = SatelliteEncoder(in_channels=4, embed_dim=128, base_channels=16)

    # 4D Single Frame: (batch, channels, H, W)
    x_4d = torch.randn(2, 4, 32, 32)
    out_4d = encoder(x_4d)
    assert out_4d.shape == (2, 128)

    # 5D Sequence: (batch, seq_len, channels, H, W)
    x_5d = torch.randn(2, 3, 4, 32, 32)
    out_5d = encoder(x_5d)
    assert out_5d.shape == (2, 3, 128)


def test_multimodal_fusion_shapes():
    """Verify MultimodalFusion concatenates and projects embeddings correctly."""
    fusion = MultimodalFusion(track_dim=64, env_dim=64, sat_dim=128, fused_dim=128)

    # 2D Inputs
    t_emb_2d = torch.randn(2, 64)
    e_emb_2d = torch.randn(2, 64)
    s_emb_2d = torch.randn(2, 128)
    fused_2d = fusion(t_emb_2d, e_emb_2d, s_emb_2d)
    assert fused_2d.shape == (2, 128)

    # 3D Sequence Inputs
    t_emb_3d = torch.randn(2, 4, 64)
    e_emb_3d = torch.randn(2, 4, 64)
    s_emb_3d = torch.randn(2, 4, 128)
    fused_3d = fusion(t_emb_3d, e_emb_3d, s_emb_3d)
    assert fused_3d.shape == (2, 4, 128)


def test_temporal_placeholder_shape():
    """Verify TemporalModelPlaceholder aggregates sequence over time into state vector."""
    temporal = TemporalModelPlaceholder(fused_dim=128, temporal_dim=128)

    # Sequence input: (batch, seq_len, fused_dim)
    x_seq = torch.randn(2, 4, 128)
    out = temporal(x_seq)
    assert out.shape == (2, 128)

    # Single-step input: (batch, fused_dim)
    x_single = torch.randn(2, 128)
    out_single = temporal(x_single)
    assert out_single.shape == (2, 128)


def test_prediction_heads_shapes():
    """Verify TrackPredictionHead and IntensityPredictionHead output dimensions."""
    track_head = TrackPredictionHead(input_dim=128, num_forecast_steps=3, coords_per_step=2)
    intensity_head = IntensityPredictionHead(input_dim=128, num_forecast_steps=3)

    state = torch.randn(2, 128)

    # Track output: (batch, 3, 2)
    track_out = track_head(state)
    assert track_out.shape == (2, 3, 2)

    # Intensity output: (batch, 3, 1)
    intensity_out = intensity_head(state)
    assert intensity_out.shape == (2, 3, 1)


def test_top_level_multimodal_model_forward():
    """Verify complete end-to-end forward pass on CycloneMultimodalModel."""
    model = CycloneMultimodalModel(
        track_input_dim=4,
        env_input_dim=6,
        sat_in_channels=4,
        track_embed_dim=32,
        env_embed_dim=32,
        sat_embed_dim=64,
        fused_dim=64,
        temporal_dim=64,
        num_forecast_steps=3,
    )

    batch_size = 2
    seq_len = 4

    # Synthetic input tensors for shape verification only
    track_x = torch.randn(batch_size, seq_len, 4)
    env_x = torch.randn(batch_size, seq_len, 6)
    sat_x = torch.randn(batch_size, seq_len, 4, 32, 32)

    preds = model(track_x, env_x, sat_x)

    assert "track" in preds
    assert "intensity" in preds
    assert preds["track"].shape == (batch_size, 3, 2)
    assert preds["intensity"].shape == (batch_size, 3, 1)
