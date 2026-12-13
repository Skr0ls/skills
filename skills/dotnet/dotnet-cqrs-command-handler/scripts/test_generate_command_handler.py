import tempfile
import textwrap
import unittest
from pathlib import Path

import generate_command_handler as gen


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
            start = orders / "Features" / "Orders" / "CreateOrder"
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


class ParsingAndRenderTests(unittest.TestCase):
    def test_parse_field_spec_requires_type_and_name(self) -> None:
        field = gen.parse_field_spec("Guid CustomerId")

        self.assertEqual(field.type_name, "Guid")
        self.assertEqual(field.name, "CustomerId")

        with self.assertRaisesRegex(ValueError, "Invalid field specification"):
            gen.parse_field_spec("Guid")

    def test_parse_dependency_spec_supports_explicit_and_derived_names(self) -> None:
        explicit_dep = gen.parse_dependency_spec("IOrdersRepository orders")
        derived_dep = gen.parse_dependency_spec("IUnitOfWork")
        generic_dep = gen.parse_dependency_spec("IRepository<Order> repository")

        self.assertEqual(explicit_dep.parameter_name, "orders")
        self.assertEqual(explicit_dep.field_name, "_orders")
        self.assertEqual(derived_dep.parameter_name, "unitOfWork")
        self.assertEqual(derived_dep.field_name, "_unitOfWork")
        self.assertEqual(generic_dep.type_name, "IRepository<Order>")
        self.assertEqual(generic_dep.parameter_name, "repository")

    def test_render_includes_required_usings_fields_dependencies_and_modifier(self) -> None:
        source = gen.render(
            name="CreateOrder",
            response="Guid",
            mediator="mediatr",
            namespace="Acme.Orders.Features.Orders.CreateOrder",
            command_fields=[
                gen.parse_field_spec("Guid CustomerId"),
                gen.parse_field_spec("string ProductCode"),
            ],
            dependencies=[
                gen.parse_dependency_spec("IOrdersRepository orders"),
                gen.parse_dependency_spec("IUnitOfWork"),
            ],
            access_modifier="internal",
        )

        self.assertIn("using System;", source)
        self.assertIn("using System.Threading;", source)
        self.assertIn("using System.Threading.Tasks;", source)
        self.assertIn("using MediatR;", source)
        self.assertIn("internal record CreateOrderCommand(Guid CustomerId, string ProductCode)", source)
        self.assertIn("internal sealed class CreateOrderCommandHandler : IRequestHandler<CreateOrderCommand, Guid>", source)
        self.assertIn("private readonly IOrdersRepository _orders;", source)
        self.assertIn("private readonly IUnitOfWork _unitOfWork;", source)
        self.assertIn("public CreateOrderCommandHandler(IOrdersRepository orders, IUnitOfWork unitOfWork)", source)
        self.assertIn("_orders = orders;", source)
        self.assertIn("_unitOfWork = unitOfWork;", source)

    def test_render_handles_unit_responses(self) -> None:
        source = gen.render(
            name="ArchiveOrder",
            response="Unit",
            mediator="dispatchr",
            namespace="Acme.Orders.Features.ArchiveOrder",
            command_fields=[],
            dependencies=[],
        )

        self.assertIn("public record ArchiveOrderCommand()", source)
        self.assertIn(": IRequest<ArchiveOrderCommand, Task>;", source)
        self.assertIn("public Task Handle(ArchiveOrderCommand request, CancellationToken cancellationToken)", source)
        self.assertIn("using DispatchR.Abstractions.Send;", source)


if __name__ == "__main__":
    unittest.main()