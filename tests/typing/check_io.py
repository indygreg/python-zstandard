# mypy: disable-error-code="func-returns-value"

import array
import io
import tarfile
from typing import BinaryIO, Union, assert_type

import zstandard

cctx = zstandard.ZstdCompressor()
dctx = zstandard.ZstdDecompressor()


def check_open(path: str, mode: str) -> None:
    assert_type(zstandard.open(path), zstandard.ZstdDecompressionReader)
    assert_type(zstandard.open(path, "rb"), zstandard.ZstdDecompressionReader)
    assert_type(zstandard.open(path, "wb"), zstandard.ZstdCompressionWriter)
    assert_type(zstandard.open(path, "ab"), zstandard.ZstdCompressionWriter)
    assert_type(zstandard.open(path, "xb"), zstandard.ZstdCompressionWriter)
    assert_type(zstandard.open(path, "r"), io.TextIOWrapper)
    assert_type(zstandard.open(path, "rt"), io.TextIOWrapper)
    assert_type(zstandard.open(path, "w"), io.TextIOWrapper)
    assert_type(zstandard.open(path, "at"), io.TextIOWrapper)
    assert_type(
        zstandard.open(path, mode),
        Union[
            zstandard.ZstdDecompressionReader,
            zstandard.ZstdCompressionWriter,
            io.TextIOWrapper,
        ],
    )

    with zstandard.open(path, "rt") as fh:
        for line in fh:
            assert_type(line, str)


class Source:
    def read(self, size: int = -1, /) -> bytes:
        return b""


class Sink:
    def write(self, data: bytes, /) -> int:
        return len(data)


def check_open_file_objects() -> None:
    assert_type(zstandard.open(Source()), zstandard.ZstdDecompressionReader)
    assert_type(zstandard.open(Source(), "rt"), io.TextIOWrapper)
    assert_type(zstandard.open(Sink(), "wb"), zstandard.ZstdCompressionWriter)
    assert_type(zstandard.open(Sink(), "wt"), io.TextIOWrapper)


def check_streams(fh: BinaryIO) -> None:
    with dctx.stream_reader(fh) as reader:
        assert_type(reader, zstandard.ZstdDecompressionReader)
        assert_type(reader.read(1), bytes)
        assert_type(reader.readinto(bytearray(1)), int)
        assert_type(reader.readinto(memoryview(bytearray(1))), int)
        assert_type(reader.seek(1), int)
        assert_type(reader.flush(), None)
        assert_type(reader.close(), None)

    writer = cctx.stream_writer(fh)
    assert_type(writer.write(memoryview(b"data")), int)
    assert_type(writer.write(array.array("B", b"data")), int)
    assert_type(writer.flush(), int)
    assert_type(writer.flush(zstandard.FLUSH_FRAME), int)
    assert_type(writer.close(), None)

    dwriter = dctx.stream_writer(fh)
    assert_type(dwriter.write(bytearray()), int)
    assert_type(dwriter.flush(), None)
    assert_type(dwriter.close(), None)


def check_streams_as_files(fh: BinaryIO, out: BinaryIO) -> None:
    def takes_binaryio(f: BinaryIO) -> None: ...

    takes_binaryio(dctx.stream_reader(fh))
    takes_binaryio(cctx.stream_writer(out))
    io.TextIOWrapper(dctx.stream_reader(fh), encoding="utf-8")
    io.TextIOWrapper(cctx.stream_writer(out), encoding="utf-8")
    tarfile.open(fileobj=dctx.stream_reader(fh), mode="r|")


def check_buffers() -> None:
    data = array.array("B", b"data")
    frame = memoryview(zstandard.compress(b"data"))
    assert_type(zstandard.compress(data), bytes)
    assert_type(cctx.compress(memoryview(b"data")), bytes)
    assert_type(cctx.compressobj().compress(bytearray(b"data")), bytes)
    assert_type(zstandard.decompress(frame), bytes)
    assert_type(dctx.decompress(bytearray(frame)), bytes)
    assert_type(zstandard.frame_content_size(frame), int)
    assert_type(zstandard.get_frame_parameters(frame).content_size, int)
    assert_type(list(dctx.read_to_iter(frame)), list[bytes])


def check_lists_of_bytes(samples: list[bytes], frames: list[bytes]) -> None:
    assert_type(
        zstandard.train_dictionary(1024, samples), zstandard.ZstdCompressionDict
    )
    assert_type(dctx.decompress_content_dict_chain(frames), bytes)
