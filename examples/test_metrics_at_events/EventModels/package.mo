within ;

package EventModels
  extends Modelica.Icons.Package;
  model PulsedSine
    extends Modelica.Icons.Example;
    Modelica.Blocks.Sources.Pulse pulse(period = 0.5, startTime = 1.25)  annotation(
      Placement(transformation(origin = {-50, 30}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Blocks.Sources.Sine sine(f = 1)  annotation(
      Placement(transformation(origin = {-50, -30}, extent = {{-10, -10}, {10, 10}})));
    Modelica.Blocks.Math.Product pulsedSignal annotation(
      Placement(transformation(origin = {10, 0}, extent = {{-10, -10}, {10, 10}})));
  equation
    connect(pulse.y, pulsedSignal.u1) annotation(
      Line(points = {{-38, 30}, {-20, 30}, {-20, 6}, {-2, 6}}, color = {0, 0, 127}));
    connect(sine.y, pulsedSignal.u2) annotation(
      Line(points = {{-38, -30}, {-20, -30}, {-20, -6}, {-2, -6}}, color = {0, 0, 127}));

  annotation(
      uses(Modelica(version = "4.1.0")),
    experiment(StartTime = 0, StopTime = 10, Tolerance = 1e-06, Interval = 0.02));
  end PulsedSine;
end EventModels;