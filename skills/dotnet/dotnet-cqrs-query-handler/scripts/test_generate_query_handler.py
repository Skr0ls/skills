import subprocess
import sys
import tempfile
import textwrap
import unittest
from pathlib import Path

import generate_query_handler as gen


SCRIPT_PATH = Path(__file__).with_name("generate_query_handler.py")


def write_file(path: Path, content: str) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(textwrap.dedent(content).strip() + "\n", encoding="utf-8")
    return path


class ProjectDetectionTests(unittest.TestCase):
    def test_resolve_project_context_prefers_nearest_ancestor_csproj(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            orders = root / "src" / "Orders"
            billing = root / "src" / "Billing"
            write_file(orders / "Orders.csproj", """
                <Project>
                  <PropertyGroup><RootNamespace>Acme.Orders</RootNamespace></PropertyGroup>
                  <ItemGroup><PackageReference Include="MediatR" /></ItemGroup>
                </Project>
            """)
            write_file(billing / "Billing.csproj", """
                <Project>
                  <PropertyGroup><RootNamespace>Acme.Billing</RootNamespace></PropertyGroup>
                </Project>
            """)
            start = orders / "Features" / "Orders" / "GetOrderById"
            start.mkdir(parents=True)

            context = gen.resolve_project_context(start)

            self.assertEqual(context.csproj, orders / "Orders.csproj")
            self.assertEqual(context.project_dir, orders)
            self.assertEqual(gen.detect_mediator(context.csproj), "mediatr")

    def test_resolve_project_context_falls_back_to_descendant_csproj(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            start = root / "workspace"
            start.mkdir()
            csproj = write_file(start / "src" / "Orders" / "Orders.csproj", """
                <Project>
                  <PropertyGroup><AssemblyName>Acme.Orders</AssemblyName></PropertyGroup>
                </Project>
            """)

            context = gen.resolve_project_context(start)

            self.assertEqual(context.csproj, csproj)
            self.assertEqual(context.project_dir, csproj.parent)

    def test_detect_mediator_finds_dispatchr_package_reference(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            csproj = write_file(Path(tmp) / "App.csproj", """
                <Project>
                  <ItemGroup>
                    <PackageReference Include="DispatchR" />
                  </ItemGroup>
                </Project>
            """)

            self.assertEqual(gen.detect_mediator(csproj), "dispatchr")


class NamespaceDetectionTests(unittest.TestCase):
    def test_detect_namespace_fallback_order(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            root_ns = write_file(root / "Root.csproj", """
                <Project>
                  <PropertyGroup>
                    <RootNamespace>Acme.Root</RootNamespace>
                    <AssemblyName>Ignored.Assembly</AssemblyName>
                  </PropertyGroup>
                </Project>
            """)
            assembly = write_file(root / "Assembly.csproj", """
                <Project>
                  <PropertyGroup><AssemblyName>Acme.Assembly</AssemblyName></PropertyGroup>
                </Project>
            """)
            stem = write_file(root / "StemName.csproj", "<Project />")

            self.assertEqual(gen.detect_namespace(root_ns), "Acme.Root")
            self.assertEqual(gen.detect_namespace(assembly), "Acme.Assembly")
            self.assertEqual(gen.detect_namespace(stem), "StemName")

    def test_build_namespace_uses_architecture_prefix(self) -> None:
        self.assertEqual(
            gen.build_namespace("Hosting", "clean", "User/VMs/Queries/GetById"),
            "Hosting.Application.Features.User.VMs.Queries.GetById",
        )
        self.assertEqual(
            gen.build_namespace("Hosting", "vsa", "User/VMs/Queries/GetById"),
            "Hosting.Features.User.VMs.Queries.GetById",
        )


class ParsingAndRenderTests(unittest.TestCase):
    def test_parse_field_spec_requires_type_and_name(self) -> None:
        field = gen.parse_field_spec("GetVmByIdRequest Request")

        self.assertEqual(field.type_name, "GetVmByIdRequest")
        self.assertEqual(field.name, "Request")

        with self.assertRaisesRegex(ValueError, "Invalid field specification"):
            gen.parse_field_spec("Guid")

    def test_parse_dependency_spec_supports_explicit_and_derived_names(self) -> None:
        repository = gen.parse_dependency_spec("IRepository<VirtualMachine> repository")
        mapper = gen.parse_dependency_spec("VmMapper")
        current_user = gen.parse_dependency_spec("ICurrentUser")

        self.assertEqual(repository.type_name, "IRepository<VirtualMachine>")
        self.assertEqual(repository.parameter_name, "repository")
        self.assertEqual(repository.field_name, "_repository")
        self.assertEqual(mapper.parameter_name, "vmMapper")
        self.assertEqual(mapper.field_name, "_vmMapper")
        self.assertEqual(current_user.parameter_name, "currentUser")
        self.assertEqual(current_user.field_name, "_currentUser")

    def test_render_includes_required_usings_fields_dependencies_and_modifier(self) -> None:
        source = gen.render(
            name="GetVmById",
            response="Result<GetVmByIdResponse>",
            mediator="mediatr",
            namespace="Hosting.Application.Features.User.VMs.Queries.GetById",
            query_fields=[gen.parse_field_spec("GetVmByIdRequest Request")],
            dependencies=[
                gen.parse_dependency_spec("IRepository<VirtualMachine> repository"),
                gen.parse_dependency_spec("VmMapper mapper"),
                gen.parse_dependency_spec("ICurrentUser currentUser"),
            ],
            access_modifier="internal",
        )

        self.assertIn("using System;", source)
        self.assertIn("using System.Threading;", source)
        self.assertIn("using System.Threading.Tasks;", source)
        self.assertIn("using MediatR;", source)
        self.assertIn("internal record GetVmByIdQuery(GetVmByIdRequest Request)", source)
        self.assertIn(
            "internal sealed class GetVmByIdQueryHandler : IRequestHandler<GetVmByIdQuery, Result<GetVmByIdResponse>>",
            source,
        )
        self.assertIn("private readonly IRepository<VirtualMachine> _repository;", source)
        self.assertIn("private readonly VmMapper _mapper;", source)
        self.assertIn("private readonly ICurrentUser _currentUser;", source)
        self.assertIn("public GetVmByIdQueryHandler(", source)
        self.assertIn("_repository = repository;", source)
        self.assertIn("_mapper = mapper;", source)
        self.assertIn("_currentUser = currentUser;", source)

    def test_render_is_safe_skeleton_only(self) -> None:
        source = gen.render(
            name="GetVms",
            response="ErrorOr<GetVmsResponse>",
            mediator="mediatr",
            namespace="Hosting.Application.Features.User.VMs.Queries.GetMany",
            query_fields=[],
            dependencies=[],
        )

        self.assertIn("// TODO: implement read-only query logic", source)
        self.assertNotIn("IUnitOfWork", source)
        self.assertNotIn("SaveChangesAsync", source)
        self.assertNotIn("Result.Ok", source)
        self.assertNotIn("Result.Fail", source)
        self.assertNotIn("Specification", source)
        self.assertNotIn("GetSingleOrDefaultAsync", source)
        self.assertNotIn("ListAsync", source)


class ContractTests(unittest.TestCase):
    def test_mediatr_contract_uses_required_response_type(self) -> None:
        source = gen.render(
            name="GetVmById",
            response="Result<GetVmByIdResponse>",
            mediator="mediatr",
            namespace="Hosting.Application.Features.User.VMs.Queries.GetById",
            query_fields=[],
            dependencies=[],
        )

        self.assertIn(": IRequest<Result<GetVmByIdResponse>>;", source)
        self.assertIn("IRequestHandler<GetVmByIdQuery, Result<GetVmByIdResponse>>", source)
        self.assertIn(
            "public Task<Result<GetVmByIdResponse>> Handle(GetVmByIdQuery request, CancellationToken cancellationToken)",
            source,
        )

    def test_dispatchr_contract_wraps_response_in_task_interface(self) -> None:
        source = gen.render(
            name="GetVmById",
            response="ErrorOr<GetVmByIdResponse>",
            mediator="dispatchr",
            namespace="Hosting.Application.Features.User.VMs.Queries.GetById",
            query_fields=[],
            dependencies=[],
        )

        self.assertIn("using DispatchR.Abstractions.Send;", source)
        self.assertIn(": IRequest<GetVmByIdQuery, Task<ErrorOr<GetVmByIdResponse>>>;", source)
        self.assertIn("IRequestHandler<GetVmByIdQuery, Task<ErrorOr<GetVmByIdResponse>>>", source)
        self.assertIn(
            "public Task<ErrorOr<GetVmByIdResponse>> Handle(GetVmByIdQuery request, CancellationToken cancellationToken)",
            source,
        )


class ResponseValidationTests(unittest.TestCase):
    def test_rejects_void_like_response_types(self) -> None:
        for response in ("", " ", "void", "Void", "Unit", "unit", "System.Void", "MediatR.Unit"):
            with self.subTest(response=response):
                with self.assertRaisesRegex(ValueError, "non-void response type|cannot be blank"):
                    gen.validate_response_type(response)

    def test_accepts_result_wrappers_dtos_and_lists(self) -> None:
        valid = [
            "Result<GetVmByIdResponse>",
            "ErrorOr<GetVmByIdResponse>",
            "CustomResult<GetVmByIdResponse>",
            "OrderDto",
            "IReadOnlyList<OrderDto>",
        ]

        for response in valid:
            with self.subTest(response=response):
                self.assertEqual(gen.validate_response_type(response), response)

    def test_validate_response_type_trims_valid_values(self) -> None:
        self.assertEqual(gen.validate_response_type("  Result<GetVmsResponse>  "), "Result<GetVmsResponse>")


class WriteModeTests(unittest.TestCase):
    def test_write_creates_query_file_and_refuses_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            out_dir = Path(tmp) / "Queries" / "GetVmById"
            command = [
                sys.executable,
                str(SCRIPT_PATH),
                "--name", "GetVmById",
                "--response", "GetVmByIdResponse",
                "--mediator", "mediatr",
                "--namespace", "Hosting",
                "--feature-path", "User/VMs/Queries/GetById",
                "--architecture", "clean",
                "--output-dir", str(out_dir),
                "--write",
            ]

            first = subprocess.run(command, text=True, capture_output=True, check=False)
            second = subprocess.run(command, text=True, capture_output=True, check=False)

            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertTrue((out_dir / "GetVmByIdQuery.cs").is_file())
            self.assertNotEqual(second.returncode, 0)
            self.assertIn("already exists", second.stderr)


if __name__ == "__main__":
    unittest.main()